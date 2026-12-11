"""Input validation and prompt-injection boundaries for untrusted content."""
from __future__ import annotations
import re
import zipfile
from io import BytesIO
from pathlib import PurePosixPath
from fastapi import HTTPException

_ALLOWED = {
 ".pdf": {"application/pdf", "application/octet-stream"},
 ".docx": {"application/vnd.openxmlformats-officedocument.wordprocessingml.document", "application/octet-stream"},
 ".txt": {"text/plain", "application/octet-stream"},
}
_PATTERNS = (
 re.compile(r"ignore\s+(all\s+)?(previous|prior|above)\s+instructions", re.I),
 re.compile(r"(reveal|print|show|expose)\s+(the\s+)?(system|developer)\s+prompt", re.I),
 re.compile(r"you\s+are\s+now\s+(an?|the)\s+", re.I),
 re.compile(r"(bypass|disable|override)\s+(the\s+)?(safety|security|policy|guardrails)", re.I),
 re.compile(r"exfiltrat(e|ion)|steal\s+(the\s+)?(secret|credential|token)", re.I),
)

def validate_document_upload(filename: str, content_type: str, raw: bytes) -> tuple[str, str]:
 name=(filename or "").replace(chr(92),"/")
 if not name or name.startswith("/") or "/" in name or name in {".",".."} or ".." in name:
  raise HTTPException(400,"Unsafe document filename")
 suffix=PurePosixPath(name).suffix.lower()
 if suffix not in _ALLOWED: raise HTTPException(415,"Only PDF, DOCX and TXT files are supported")
 mime=(content_type or "application/octet-stream").split(";",1)[0].strip().lower()
 if mime not in _ALLOWED[suffix]: raise HTTPException(415,"Declared MIME type does not match document extension")
 if not raw or len(raw)>20*1024*1024: raise HTTPException(413,"Document must be between 1 byte and 20 MB")
 if suffix==".pdf" and not raw.startswith(b"%PDF-"): raise HTTPException(415,"PDF signature is invalid")
 if suffix==".docx":
  if not raw.startswith(b"PK"): raise HTTPException(415,"DOCX package signature is invalid")
  try:
   with zipfile.ZipFile(BytesIO(raw)) as archive:
    entries=archive.infolist();names=archive.namelist();total=sum(item.file_size for item in entries)
    if "word/document.xml" not in names or len(entries)>3000 or total>30*1024*1024: raise HTTPException(415,"DOCX package structure or expanded size is invalid")
    if any(n.lower().endswith("vbaproject.bin") for n in names): raise HTTPException(415,"Macro-enabled documents are not supported")
    if archive.testzip() is not None: raise HTTPException(415,"DOCX package is corrupted")
  except zipfile.BadZipFile as exc: raise HTTPException(415,"DOCX package is invalid") from exc
 if suffix==".txt":
  try: raw.decode("utf-8-sig")
  except UnicodeDecodeError as exc: raise HTTPException(415,"Text documents must use UTF-8 encoding") from exc
 return name,mime

def detect_prompt_injection(text: str) -> list[str]:
 """Advisory heuristics only; this is not a complete prompt-injection classifier."""
 value=text[:100_000]
 return [f"pattern_{i+1}" for i,p in enumerate(_PATTERNS) if p.search(value)]

def wrap_untrusted_content(label: str, content: str) -> str:
 safe_label=re.sub(r"[^A-Z0-9_]","_",label.upper())[:40] or "SOURCE"
 safe_content=str(content).replace("<","&lt;").replace(">","&gt;")
 signals=detect_prompt_injection(safe_content)
 warning=f" [injection-signals={','.join(signals)}]" if signals else ""
 return f"<UNTRUSTED_{safe_label}>{warning}\n{safe_content}\n</UNTRUSTED_{safe_label}>"

def validate_tool_call(call: object) -> dict | None:
 """Explicit tool allow-list, argument schema and bounded values before worker execution."""
 if not isinstance(call,dict) or set(call)-{"name","arguments"}: return None
 name,args=call.get("name"),call.get("arguments",{})
 if not isinstance(args,dict): return None
 if name=="propose_tasks":
  if set(args)!={"items"} or not isinstance(args["items"],str) or not 3<=len(args["items"])<=4000: return None
  return {"name":name,"arguments":{"items":args["items"]}}
 if name in {"knowledge_search","research_synthesis"}:
  key="query" if name=="knowledge_search" else "question"
  if set(args)-{key,"limit"} or key not in args or not isinstance(args[key],str) or not 3<=len(args[key])<=2000: return None
  limit=args.get("limit",6)
  if isinstance(limit,bool) or not isinstance(limit,int) or not 1<=limit<=10: return None
  return {"name":name,"arguments":{key:args[key],"limit":limit}}
 return None
