import ssl
import socket
import requests
import dns.resolver
from datetime import datetime
from google.cloud import storage
import json
import os

DOMAINS_TO_CHECK = ['www.google.com', 'developers.google.com']

def domain_health_check():
    storage_client = storage.Client()
    results = []
    
    for domain in DOMAINS_TO_CHECK:
        result = {
            'domain': domain, 
            'timestamp': datetime.utcnow().isoformat(), 
            'ssl_valid': False, 
            'dns_resolves': False, 
            'http_responds': False
        }
        
        # 1. Check SSL
        try:
            context = ssl.create_default_context()
            with socket.create_connection((domain, 443), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=domain) as ssock:
                    result['ssl_valid'] = True
        except Exception: 
            pass
            
        # 2. Check DNS
        try:
            if dns.resolver.resolve(domain, 'A'): 
                result['dns_resolves'] = True
        except Exception: 
            pass
            
        # 3. Check HTTP
        try:
            if requests.get(f'https://{domain}', timeout=10).status_code < 400: 
                result['http_responds'] = True
        except Exception: 
            pass
            
        results.append(result)
        
        # --- THE NEW ALARM TRIGGER ---
        if not result['ssl_valid'] or not result['http_responds']:
            print(f"CRITICAL ALERT: {domain} is failing health checks!")
            
    # Save to Storage        
    bucket = storage_client.bucket(os.environ.get('BUCKET_NAME'))
    blob = bucket.blob(f"results/{datetime.utcnow().strftime('%Y%m%d-%H%M%S')}.json")
    blob.upload_from_string(json.dumps(results, indent=2))
    print("Health check completed.")

if __name__ == "__main__":
    domain_health_check()