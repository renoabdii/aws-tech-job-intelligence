import json
import os
import re
import urllib.request
from datetime import datetime, timezone, timedelta
import boto3

s3 = boto3.client('s3')
BUCKET_NAME = os.environ.get('BUCKET_NAME', 'reno_job_market_datalake_2026')
TELEGRAM_TOKEN = os.environ.get('TELEGRAM_BOT_TOKEN', '')
TELEGRAM_CHAT_ID = os.environ.get('TELEGRAM_CHAT_ID', '')

TARGET_SKILLS = [
    'python', 'sql', 'react', 'typescript', 'javascript', 'tailwind',
    'aws', 'docker', 'laravel', 'mysql', 'etl', 'data', 'frontend', 'api'
]

def clean_html(raw_html):
    cleanr = re.compile('<.*?>')
    return re.sub(cleanr, ' ', raw_html).strip()

def extract_skills(text):
    text_lower = text.lower()
    return [skill for skill in TARGET_SKILLS if re.search(rf'\b{re.escape(skill)}\b', text_lower)]

def send_telegram_alert(top_jobs, total_scanned):
    if not TELEGRAM_TOKEN or not TELEGRAM_CHAT_ID or not top_jobs:
        return
    
    lines = [f"📊 *Daily Tech Job Radar* ({total_scanned} lowongan dipindai)\n"]
    for idx, job in enumerate(top_jobs[:5], 1):
        skills_str = ", ".join(job['matched_skills']).upper()
        lines.append(
            f"{idx}. *{job['title']}* — _{job['company']}_\n"
            f"   🎯 Match: {job['match_score']} skills ({skills_str})\n"
            f"   🔗 [Lamar di sini]({job['url']})\n"
        )
    
    payload = json.dumps({
        "chat_id": TELEGRAM_CHAT_ID,
        "text": "\n".join(lines),
        "parse_mode": "Markdown",
        "disable_web_page_preview": True
    }).encode('utf-8')
    
    req = urllib.request.Request(
        f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage",
        data=payload,
        headers={'Content-Type': 'application/json'}
    )
    urllib.request.urlopen(req, timeout=10)

def lambda_handler(event, context):
    wib = timezone(timedelta(hours=7))
    now = datetime.now(wib)
    date_str = now.strftime('%Y-%m-%d')

    api_url = "https://remotive.com/api/remote-jobs?limit=50"
    req = urllib.request.Request(api_url, headers={'User-Agent': 'AWS-Job-Intel/1.0'})
    
    with urllib.request.urlopen(req, timeout=15) as response:
        raw_data = json.loads(response.read().decode('utf-8'))

    bronze_key = f"bronze-raw/year={now.year}/month={now.month:02d}/jobs_{date_str}_{now.strftime('%H%M')}.json"
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=bronze_key,
        Body=json.dumps(raw_data, indent=2),
        ContentType='application/json'
    )

    jobs = raw_data.get('jobs', [])
    transformed_lines = []
    processed_jobs = []

    for job in jobs:
        title = job.get('title', '')
        desc_clean = clean_html(job.get('description', ''))
        combined_text = f"{title} {job.get('category', '')} {desc_clean}"
        
        matched_skills = extract_skills(combined_text)
        record = {
            "snapshot_date": date_str,
            "job_id": str(job.get('id')),
            "title": title,
            "company": job.get('company_name', 'Unknown'),
            "category": job.get('category', 'General'),
            "job_type": job.get('job_type', 'full_time'),
            "location": job.get('candidate_required_location', 'Worldwide'),
            "matched_skills": matched_skills,
            "match_score": len(matched_skills),
            "url": job.get('url', '')
        }
        processed_jobs.append(record)
        transformed_lines.append(json.dumps(record))

    silver_key = f"silver-processed/dt={date_str}/jobs_{now.strftime('%H%M')}.json"
    s3.put_object(
        Bucket=BUCKET_NAME,
        Key=silver_key,
        Body="\n".join(transformed_lines),
        ContentType='application/json'
    )

    top_matches = sorted(processed_jobs, key=lambda x: x['match_score'], reverse=True)
    send_telegram_alert([j for j in top_matches if j['match_score'] >= 2], len(processed_jobs))

    return {
        "statusCode": 200,
        "body": json.dumps({
            "message": "Tech Job Intelligence ETL berhasil dijalankan",
            "jobs_analyzed": len(processed_jobs),
            "top_match_count": len([j for j in top_matches if j['match_score'] >= 2])
        })
    }
