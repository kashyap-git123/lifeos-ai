"""Provider boundary for local Ollama chat-completions with JSON mode."""
from dataclasses import dataclass
import httpx
from lifeos_ai.core.config import Settings
from lifeos_ai.services.prompt_templates import PLANNER_SYSTEM_PROMPT,planner_prompt
@dataclass
class ModelResult:
 content:str
 model:str
 provider:str
 prompt_tokens_estimate:int
class ModelUnavailable(RuntimeError):pass
class ModelOutputError(RuntimeError):pass
class OllamaGateway:
 def __init__(self,settings:Settings):self.settings=settings
 async def generate_planner_json(self,payload:dict)->ModelResult:
  prompt=planner_prompt(payload);estimate=max(1,(len(PLANNER_SYSTEM_PROMPT)+len(prompt)+3)//4)
  if estimate>self.settings.ollama_num_ctx:raise ModelOutputError(f"Planner input exceeds configured context budget ({estimate} estimated tokens).")
  body={"model":self.settings.ollama_model,"stream":False,"format":"json","messages":[{"role":"system","content":PLANNER_SYSTEM_PROMPT},{"role":"user","content":prompt}],"options":{"num_ctx":self.settings.ollama_num_ctx,"temperature":0.1}}
  try:
   async with httpx.AsyncClient(timeout=self.settings.ollama_timeout_seconds) as client:
    response=await client.post(self.settings.ollama_base_url.rstrip("/")+"/api/chat",json=body);response.raise_for_status();data=response.json()
  except (httpx.HTTPError,ValueError) as exc:raise ModelUnavailable("Local Ollama is unavailable. Start Ollama and pull the configured model.") from exc
  content=data.get("message",{}).get("content")
  if not isinstance(content,str) or not content.strip():raise ModelOutputError("Ollama returned an empty response.")
  return ModelResult(content,str(data.get("model",self.settings.ollama_model)),"ollama",estimate)

def chat_json(prompt: str, system: str = "Return valid JSON only.") -> dict:
 """Synchronous JSON-mode call for document Q&A and experimental query decomposition."""
 settings = __import__("lifeos_ai.core.config", fromlist=["get_settings"]).get_settings()
 try:
  response = httpx.post(settings.ollama_base_url.rstrip("/")+"/api/chat",
   json={"model":settings.ollama_model,"stream":False,"format":"json","messages":[{"role":"system","content":system},{"role":"user","content":prompt}],"options":{"num_ctx":settings.ollama_num_ctx,"temperature":0.1}},
   timeout=settings.ollama_timeout_seconds)
  response.raise_for_status()
  import json
  payload=json.loads(response.json().get("message",{}).get("content",""))
  if not isinstance(payload,dict): raise ValueError("Expected JSON object")
  return payload
 except (httpx.HTTPError,ValueError,TypeError) as exc:
  raise ModelUnavailable("Local Ollama JSON generation is unavailable.") from exc
