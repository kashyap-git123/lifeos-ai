package com.lifeosai.backend.knowledge.service;
import org.springframework.http.HttpStatus;import org.springframework.web.multipart.MultipartFile;import org.springframework.web.server.ResponseStatusException;
import java.nio.ByteBuffer;import java.nio.charset.CodingErrorAction;import java.nio.charset.StandardCharsets;import java.util.Locale;import java.util.regex.Pattern;
/** Validates safe filename, size, MIME declaration and basic file signatures before ingestion. */
public final class DocumentUploadValidator {
 private static final long MAX_BYTES=20L*1024*1024;private static final Pattern SAFE=Pattern.compile("[A-Za-z0-9][A-Za-z0-9._ -]{0,200}");
 private DocumentUploadValidator(){}
 public static String validate(MultipartFile file)throws java.io.IOException{
  if(file==null||file.isEmpty())throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"Select a non-empty document.");
  if(file.getSize()>MAX_BYTES)throw new ResponseStatusException(HttpStatus.PAYLOAD_TOO_LARGE,"Document exceeds the 20 MB limit.");
  String original=file.getOriginalFilename();if(original==null)throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"A file name is required.");
  String name=original.replace((char)92,'/');if(name.contains("..")||name.contains("/")||!SAFE.matcher(name).matches())throw new ResponseStatusException(HttpStatus.BAD_REQUEST,"The document file name is not safe.");
  String lower=name.toLowerCase(Locale.ROOT);byte[] bytes=file.getBytes();String mime=file.getContentType()==null?"application/octet-stream":file.getContentType().split(";",2)[0].trim().toLowerCase(Locale.ROOT);
  if(lower.endsWith(".pdf")){
   if(!mime.equals("application/pdf")&&!mime.equals("application/octet-stream"))throw new ResponseStatusException(HttpStatus.UNSUPPORTED_MEDIA_TYPE,"PDF MIME type does not match extension.");
   if(bytes.length<5||!new String(bytes,0,5,StandardCharsets.US_ASCII).equals("%PDF-"))throw new ResponseStatusException(HttpStatus.UNSUPPORTED_MEDIA_TYPE,"File content is not a valid PDF.");
  }else if(lower.endsWith(".docx")){
   if(!mime.equals("application/vnd.openxmlformats-officedocument.wordprocessingml.document")&&!mime.equals("application/octet-stream"))throw new ResponseStatusException(HttpStatus.UNSUPPORTED_MEDIA_TYPE,"DOCX MIME type does not match extension.");
   if(bytes.length<4||bytes[0]!='P'||bytes[1]!='K')throw new ResponseStatusException(HttpStatus.UNSUPPORTED_MEDIA_TYPE,"File content is not a DOCX package.");
  }else if(lower.endsWith(".txt")){
   if(!mime.equals("text/plain")&&!mime.equals("application/octet-stream"))throw new ResponseStatusException(HttpStatus.UNSUPPORTED_MEDIA_TYPE,"TXT MIME type does not match extension.");
   try{StandardCharsets.UTF_8.newDecoder().onMalformedInput(CodingErrorAction.REPORT).onUnmappableCharacter(CodingErrorAction.REPORT).decode(ByteBuffer.wrap(bytes));}
   catch(Exception ex){throw new ResponseStatusException(HttpStatus.UNSUPPORTED_MEDIA_TYPE,"Text documents must use UTF-8 encoding.");}
  }else throw new ResponseStatusException(HttpStatus.UNSUPPORTED_MEDIA_TYPE,"Only PDF, DOCX and TXT files are supported.");
  return name;
 }
}