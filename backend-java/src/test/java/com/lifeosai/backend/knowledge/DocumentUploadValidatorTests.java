package com.lifeosai.backend.knowledge;
import com.lifeosai.backend.knowledge.service.DocumentUploadValidator;import org.junit.jupiter.api.Test;import org.springframework.mock.web.MockMultipartFile;import org.springframework.web.server.ResponseStatusException;import static org.junit.jupiter.api.Assertions.*;
class DocumentUploadValidatorTests{
 @Test void acceptsUtf8Text()throws Exception{var f=new MockMultipartFile("file","notes.txt","text/plain","hello".getBytes(java.nio.charset.StandardCharsets.UTF_8));assertEquals("notes.txt",DocumentUploadValidator.validate(f));}
 @Test void rejectsTraversal(){var f=new MockMultipartFile("file","../secret.txt","text/plain","hello".getBytes());assertThrows(ResponseStatusException.class,()->DocumentUploadValidator.validate(f));}
 @Test void rejectsFakePdf(){var f=new MockMultipartFile("file","fake.pdf","application/pdf","not pdf".getBytes());assertThrows(ResponseStatusException.class,()->DocumentUploadValidator.validate(f));}
 @Test void rejectsUnsupportedExtension(){var f=new MockMultipartFile("file","payload.exe","application/octet-stream","MZ".getBytes());assertThrows(ResponseStatusException.class,()->DocumentUploadValidator.validate(f));}
}