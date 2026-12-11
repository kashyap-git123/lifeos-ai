import base64

def test_document_upload_rejects_fake_pdf_before_database(client):
    response=client.post("/internal/v1/knowledge/documents",headers={"X-Internal-Service-Token":"test-internal-token"},
      json={"userContext":{"userId":1},"filename":"fake.pdf","contentType":"application/pdf","contentBase64":base64.b64encode(b"not a pdf").decode()})
    assert response.status_code==415

def test_document_upload_rejects_path_traversal(client):
    response=client.post("/internal/v1/knowledge/documents",headers={"X-Internal-Service-Token":"test-internal-token"},
      json={"userContext":{"userId":1},"filename":"../secret.txt","contentType":"text/plain","contentBase64":base64.b64encode(b"private text").decode()})
    assert response.status_code==400
