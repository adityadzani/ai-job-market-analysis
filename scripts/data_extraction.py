import requests
import json
import pandas as pd
import time
from datetime import datetime

BASE_URL = "https://api.sejutacita.id/v1/explore-job/job"
HEADERS = {
    'accept': 'application/json, text/plain, */*',
    'origin': 'https://dealls.com',
    'referer': 'https://dealls.com/',
    'user-agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

def fetch_jobs():
    all_jobs = []
    page = 1
    total_pages = 1
    limit = 50
    
    while page <= total_pages:
        url = f"{BASE_URL}?page={page}&sortParam=mostRelevant&sortBy=asc&published=true&limit={limit}&status=active"
        print(f"Fetching page {page} of {total_pages}...")
        
        try:
            response = requests.get(url, headers=HEADERS)
            response.raise_for_status()
            data = response.json()
            
            jobs = data.get('data', {}).get('docs', [])
            all_jobs.extend(jobs)
            
            if page == 1:
                total_pages = data.get('data', {}).get('totalPages', 1)
            
            page += 1
            time.sleep(0.5)
        except Exception as e:
            print(f"Error fetching page {page}: {e}")
            break
            
    print(f"Successfully fetched {len(all_jobs)} jobs.")
    return all_jobs

def process_jobs(jobs):
    processed = []
    for job in jobs:
        skills = job.get('skills', [])
        skill_names = [s.get('name') for s in skills if isinstance(s, dict) and s.get('name')]
        
        salary = job.get('salaryRange') or {}
        company = job.get('company') or {}
        insight = company.get('insight') or {}
        stats = job.get('stats') or {}
        
        processed.append({
            'job_id': job.get('id'),
            'role': job.get('role'),
            'company_name': company.get('name'),
            'sector': company.get('sector'),
            'funding_stage': insight.get('fundingStage'),
            'workplace_type': job.get('workplaceType'),
            'salary_start': salary.get('start'),
            'salary_end': salary.get('end'),
            'urgently_needed': job.get('urgentlyNeeded', False),
            'published_at': job.get('publishedAt'),
            'skills': ", ".join(skill_names),
            'view_count': stats.get('viewCount', 0),
            'applicant_count': stats.get('applicantCount', 0),
            'non_curated_count': stats.get('nonCuratedCount', 0),
        })
    return pd.DataFrame(processed)

if __name__ == "__main__":
    jobs_data = fetch_jobs()
    df = process_jobs(jobs_data)
    output_file = "jobs_raw.csv"
    df.to_csv(output_file, index=False)
    print(f"Data saved to {output_file}")
    print(f"Columns: {df.columns.tolist()}")
    print(f"\nDemand stats sample:")
    print(df[['role','view_count','applicant_count']].head(10))
