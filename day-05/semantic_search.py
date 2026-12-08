import os
import numpy as np
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Load environment variables from .env
load_dotenv()

# Initialize the Gemini client (automatically reads GEMINI_API_KEY)
client = genai.Client()

# 1. 20 Sample CloudSwift IT/Cloud FAQ Entries
faqs = [
    {
        "question": "How do I reset my CloudSwift SSO password?",
        "answer": "Go to id.cloudswift.internal, click 'Forgot Password', and verify via your authenticator app."
    },
    {
        "question": "How do I connect to the corporate VPN when working remotely?",
        "answer": "Open the CloudSwift WireGuard client, select 'corp-gateway-us', and authenticate with your SSO credentials."
    },
    {
        "question": "What should I do if a production EC2 or cloud instance goes down?",
        "answer": "Check the CloudSwift Status Page first, then page the on-call SRE team via PagerDuty under #inc-cloud."
    },
    {
        "question": "How can I view or download my monthly CloudSwift billing invoices?",
        "answer": "Navigate to Billing & Cost Management > Invoices in the admin console to download PDF or CSV statements."
    },
    {
        "question": "How do I request higher vCPU or GPU quota limits for my project?",
        "answer": "Submit a Quota Increase ticket in the IT Service Desk specifying the region, instance type, and business justification."
    },
    {
        "question": "Why am I getting an 'Access Denied' error when reading from an S3 storage bucket?",
        "answer": "Verify that your IAM role has the 's3:GetObject' permission attached and that the bucket policy allows your VPC."
    },
    {
        "question": "How do I set up Multi-Factor Authentication (MFA) on a new phone?",
        "answer": "Log into your security profile from a trusted device, revoke the old MFA token, and scan the new QR code."
    },
    {
        "question": "How do I rotate compromised API keys or secrets?",
        "answer": "Immediately revoke the exposed key in CloudSwift Vault, generate a new key pair, and update your CI/CD secrets."
    },
    {
        "question": "What is the process for requesting a new software license like Figma or JetBrains?",
        "answer": "Open the Software Catalog in the IT portal, select the tool, and route the request to your manager for approval."
    },
    {
        "question": "How do I configure SSH access to a staging Linux server?",
        "answer": "Upload your public Ed25519 SSH key to the Bastion Host portal and connect using 'ssh user@bastion.cloudswift.internal'."
    },
    {
        "question": "Why is my Docker build failing with a rate limit error?",
        "answer": "Configure Docker to pull through our internal registry mirror at registry.cloudswift.internal instead of Docker Hub."
    },
    {
        "question": "How do I set up billing alerts to avoid unexpected cloud overages?",
        "answer": "Go to Budgets in the Cloud Console and create a threshold alert at 50%, 80%, and 100% of your monthly allocation."
    },
    {
        "question": "Who do I contact if my company laptop is lost or stolen?",
        "answer": "Call the 24/7 Security Operations Center hotline immediately so they can remotely wipe and lock the device."
    },
    {
        "question": "How do I connect a custom domain and SSL certificate to my web app?",
        "answer": "Add a CNAME record pointing to your load balancer and enable managed TLS certificates in CloudSwift Edge."
    },
    {
        "question": "How do I get read-only access to the production PostgreSQL database?",
        "answer": "Request temporary JIT (Just-In-Time) database credentials through Teleport, valid for up to 4 hours."
    },
    {
        "question": "Why is my VPN connection dropping every few minutes?",
        "answer": "Switch your VPN protocol from UDP to TCP in client settings, especially if you are on hotel or public Wi-Fi."
    },
    {
        "question": "How do I restore a deleted file from cloud object storage?",
        "answer": "Enable 'Show Versions' in the bucket console, locate the delete marker, and restore the previous object version."
    },
    {
        "question": "How do I add a new team member to our GitHub organization?",
        "answer": "Have the new hire join the 'engineering-github' Okta group; GitHub access provisions automatically within 15 minutes."
    },
    {
        "question": "What are the supported regions for hosting GDPR-compliant customer data?",
        "answer": "All EU customer data must be deployed strictly in 'eu-central-1' (Frankfurt) or 'eu-west-1' (Dublin)."
    },
    {
        "question": "How do I dispute an unrecognized charge on my department's cloud bill?",
        "answer": "Tag the resource ID in Cost Explorer and open a Billing Inquiry ticket with FinOps within 30 days of the statement date."
    }
]

def get_embedding(texts: list[str], task_type: str) -> list[np.ndarray]:
    """Generates embeddings using gemini-embedding-001."""
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
        config=types.EmbedContentConfig(task_type=task_type)
    )
    return [np.array(emb.values) for emb in response.embeddings]

def cosine_similarity(vec_a: np.ndarray, vec_b: np.ndarray) -> float:
    """Computes cosine similarity between two 1D numpy vectors."""
    return float(np.dot(vec_a, vec_b) / (np.linalg.norm(vec_a) * np.linalg.norm(vec_b)))

def search_faqs(query: str, faq_list: list[dict], faq_embeddings: list[np.ndarray], top_k: int = 3):
    """Embeds a user query and returns the top-k closest FAQ matches."""
    query_embedding = get_embedding([query], task_type="RETRIEVAL_QUERY")[0]
    
    scored_results = []
    for idx, faq_emb in enumerate(faq_embeddings):
        score = cosine_similarity(query_embedding, faq_emb)
        scored_results.append((score, faq_list[idx]))
    
    # Sort descending by similarity score
    scored_results.sort(key=lambda x: x[0], reverse=True)
    return scored_results[:top_k]

if __name__ == "__main__":
    print("Generating embeddings for 20 CloudSwift FAQs...")
    # Combine question and answer so the embedding captures full semantic context
    faq_texts = [f"Q: {item['question']} A: {item['answer']}" for item in faqs]
    faq_embeddings = get_embedding(faq_texts, task_type="RETRIEVAL_DOCUMENT")
    print("Embeddings generated successfully!\n" + "=" * 60)

    # 5 Sample Questions (including paraphrased / non-keyword matches)
    sample_queries = [
        "I forgot my login credentials and got locked out of my account.",
        "Our European users need their data kept strictly inside the EU for privacy laws.",
        "The live website crashed and customers can't reach the server.",
        "I upgraded to a new iPhone and now my two-factor codes are gone.",
        "Someone accidentally wiped an important file from our storage bucket, can we get it back?"
    ]

    for query in sample_queries:
        print(f"\nUser Question: \"{query}\"")
        top_matches = search_faqs(query, faqs, faq_embeddings, top_k=3)
        
        for rank, (score, faq) in enumerate(top_matches, start=1):
            print(f"  {rank}. [Score: {score:.4f}] {faq['question']}")
            print(f"     -> {faq['answer']}")
        print("-" * 60)
