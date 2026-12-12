package com.lifeosai.backend.knowledge;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertThrows;

import java.io.ByteArrayOutputStream;
import java.util.zip.ZipEntry;
import java.util.zip.ZipOutputStream;

import org.junit.jupiter.api.Test;
import org.springframework.mock.web.MockMultipartFile;
import org.springframework.web.server.ResponseStatusException;

import com.lifeosai.backend.knowledge.service.DocumentUploadValidator;

class DocumentUploadValidatorTests {
    private static final String DOCX_MIME =
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document";

    @Test
    void acceptsUtf8Text() throws Exception {
        var file = new MockMultipartFile("file", "notes.txt", "text/plain", "hello".getBytes(java.nio.charset.StandardCharsets.UTF_8));
        assertEquals("notes.txt", DocumentUploadValidator.validate(file));
    }

    @Test
    void rejectsTraversal() {
        var file = new MockMultipartFile("file", "../secret.txt", "text/plain", "hello".getBytes());
        assertThrows(ResponseStatusException.class, () -> DocumentUploadValidator.validate(file));
    }

    @Test
    void rejectsFakePdf() {
        var file = new MockMultipartFile("file", "fake.pdf", "application/pdf", "not pdf".getBytes());
        assertThrows(ResponseStatusException.class, () -> DocumentUploadValidator.validate(file));
    }

    @Test
    void rejectsUnsupportedExtension() {
        var file = new MockMultipartFile("file", "payload.exe", "application/octet-stream", "MZ".getBytes());
        assertThrows(ResponseStatusException.class, () -> DocumentUploadValidator.validate(file));
    }

    @Test
    void acceptsStructurallyValidDocx() throws Exception {
        var file = new MockMultipartFile("file", "notes.docx", DOCX_MIME,
                zip("word/document.xml", "<document/>"));
        assertEquals("notes.docx", DocumentUploadValidator.validate(file));
    }

    @Test
    void rejectsZipWithoutWordDocument() throws Exception {
        var file = new MockMultipartFile("file", "notes.docx", DOCX_MIME,
                zip("word/styles.xml", "<styles/>"));
        assertThrows(ResponseStatusException.class, () -> DocumentUploadValidator.validate(file));
    }

    @Test
    void rejectsMacroEnabledDocx() throws Exception {
        var output = new ByteArrayOutputStream();
        try (var zip = new ZipOutputStream(output)) {
            zip.putNextEntry(new ZipEntry("word/document.xml"));
            zip.write("<document/>".getBytes());
            zip.closeEntry();
            zip.putNextEntry(new ZipEntry("word/vbaProject.bin"));
            zip.write(new byte[] {1, 2, 3});
            zip.closeEntry();
        }
        var file = new MockMultipartFile("file", "notes.docx", DOCX_MIME, output.toByteArray());
        assertThrows(ResponseStatusException.class, () -> DocumentUploadValidator.validate(file));
    }

    private static byte[] zip(String name, String content) throws Exception {
        var output = new ByteArrayOutputStream();
        try (var zip = new ZipOutputStream(output)) {
            zip.putNextEntry(new ZipEntry(name));
            zip.write(content.getBytes(java.nio.charset.StandardCharsets.UTF_8));
            zip.closeEntry();
        }
        return output.toByteArray();
    }
}
