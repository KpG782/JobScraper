#!/usr/bin/env python3
import csv
import json
from datetime import datetime
from jobspy import scrape_jobs
import pandas as pd

def scrape_romega_jobs():
    print("Scraping Romega Solutions jobs...")
    
    try:
        jobs = scrape_jobs(
            site_name=["linkedin"],
            search_term="Romega Solutions",
            location="",
            results_wanted=50,
            hours_old=720,
            linkedin_fetch_description=True,
            description_format="markdown",
            verbose=1
        )
        
        print(f"Found {len(jobs)} jobs")
        
        jobs_list = jobs.to_dict('records')
        
        # Convert dates and handle NaN
        for job in jobs_list:
            for key, value in job.items():
                if hasattr(value, 'isoformat'):
                    job[key] = value.isoformat()
                elif pd.isna(value):
                    job[key] = None
        
        # Save JSON
        output = {
            "timestamp": datetime.now().isoformat(),
            "total_jobs": len(jobs_list),
            "jobs": jobs_list
        }
        
        with open('romega_jobs.json', 'w', encoding='utf-8') as f:
            json.dump(output, f, indent=2, ensure_ascii=False)
        
        # Save CSV
        if jobs_list:
            with open('romega_jobs.csv', 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=jobs_list[0].keys())
                writer.writeheader()
                writer.writerows(jobs_list)
        
        print(f"Saved to romega_jobs.json and romega_jobs.csv")
        return True
        
    except Exception as e:
        print(f"Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    scrape_romega_jobs()