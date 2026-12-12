package com.lifeosai.backend.knowledge.service;

import java.io.ByteArrayInputStream;
import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.charset.CodingErrorAction;
import java.nio.charset.StandardCharsets;
import java.util.Locale;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import java.util.regex.Pattern;

import org.springframework.http.HttpStatus;
import org.springframework.web.multipart.MultipartFile;
import org.springframework.web.server.ResponseStatusException;

/** Validates document names, declared MIME types, signatures and bounded DOCX archives. */
public final class DocumentUploadValidator {
    private static final long MAX_BYTES = 20L * 1024 * 1024;
    private static final long MAX_DOCX_EXPANDED_BYTES = 30L * 1024 * 1024;
    private static final int MAX_DOCX_ENTRIES = 3_000;
    private static final Pattern SAFE = Pattern.compile("[A-Za-z0-9][A-Za-z0-9._ -]{0,200}");
    private static final String DOCX_MIME =
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document";

    private DocumentUploadValidator() {}

    public static String validate(MultipartFile file) throws IOException {
        if (file == null || file.isEmpty()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "Select a non-empty document.");
        }
        if (file.getSize() > MAX_BYTES) {
            throw new ResponseStatusException(HttpStatus.PAYLOAD_TOO_LARGE, "Document exceeds the 20 MB limit.");
        }

        String original = file.getOriginalFilename();
        if (original == null) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "A file name is required.");
        }
        String name = original.replace('\\\\', '/');
        if (name.contains("..") || name.contains("/") || !SAFE.matcher(name).matches()) {
            throw new ResponseStatusException(HttpStatus.BAD_REQUEST, "The document file name is not safe.");
        }

        String lower = name.toLowerCase(Locale.ROOT);
        byte[] bytes = file.getBytes();
        String mime = file.getContentType() == null
                ? "application/octet-stream"
                : file.getContentType().split(";", 2)[0].trim().toLowerCase(Locale.ROOT);

        if (lower.endsWith(".pdf")) {
            requireMime(mime, "application/pdf", "PDF");
            if (bytes.length < 5 || !new String(bytes, 0, 5, StandardCharsets.US_ASCII).equals("%PDF-")) {
                throw unsupported("File content is not a valid PDF.");
            }
        } else if (lower.endsWith(".docx")) {
            requireMime(mime, DOCX_MIME, "DOCX");
            validateDocx(bytes);
        } else if (lower.endsWith(".txt")) {
            requireMime(mime, "text/plain", "TXT");
            try {
                StandardCharsets.UTF_8.newDecoder()
                        .onMalformedInput(CodingErrorAction.REPORT)
                        .onUnmappableCharacter(CodingErrorAction.REPORT)
                        .decode(ByteBuffer.wrap(bytes));
            } catch (Exception ex) {
                throw unsupported("Text documents must use UTF-8 encoding.");
            }
        } else {
            throw unsupported("Only PDF, DOCX and TXT files are supported.");
        }
        return name;
    }

    private static void requireMime(String actual, String expected, String label) {
        if (!actual.equals(expected) && !actual.equals("application/octet-stream")) {
            throw unsupported(label + " MIME type does not match extension.");
        }
    }

    private static void validateDocx(byte[] bytes) throws IOException {
        if (bytes.length < 4 || bytes[0] != 'P' || bytes[1] != 'K') {
            throw unsupported("File content is not a DOCX package.");
        }

        int entries = 0;
        long expandedBytes = 0;
        boolean hasDocument = false;
        try (ZipInputStream zip = new ZipInputStream(new ByteArrayInputStream(bytes))) {
            ZipEntry entry;
            byte[] buffer = new byte[8_192];
            while ((entry = zip.getNextEntry()) != null) {
                entries++;
                String entryName = entry.getName().toLowerCase(Locale.ROOT);
                if (entries > MAX_DOCX_ENTRIES) {
                    throw unsupported("DOCX package contains too many entries.");
                }
                if (entryName.equals("word/document.xml")) {
                    hasDocument = true;
                }
                if (entryName.endsWith("vbaproject.bin")) {
                    throw unsupported("Macro-enabled documents are not supported.");
                }
                int read;
                while ((read = zip.read(buffer)) != -1) {
                    expandedBytes += read;
                    if (expandedBytes > MAX_DOCX_EXPANDED_BYTES) {
                        throw unsupported("DOCX expanded content exceeds the 30 MB limit.");
                    }
                }
                zip.closeEntry();
            }
        } catch (IOException ex) {
            throw unsupported("DOCX package is invalid or corrupted.");
        }
        if (!hasDocument) {
            throw unsupported("DOCX package does not contain word/document.xml.");
        }
    }

    private static ResponseStatusException unsupported(String message) {
        return new ResponseStatusException(HttpStatus.UNSUPPORTED_MEDIA_TYPE, message);
    }
}
