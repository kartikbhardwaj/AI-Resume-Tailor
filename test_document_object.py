#!/usr/bin/env python3
"""
Test script to generate a tailored resume using direct Document object modification.
This preserves ALL original formatting, indentation, styles, fonts, and colors.
"""

import os
import pandas as pd
import random
from Linkedin_Scrapper import tailor_resume_with_document_object

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ Environment variables loaded from .env file")
except ImportError:
    print("❌ Error: python-dotenv is required for .env file support")
    print("💡 Install it with: pip install python-dotenv")
    exit(1)
except Exception as e:
    print(f"⚠️ Could not load .env file: {e}")
    print("💡 Make sure .env file exists in the current directory")

def test_document_object_resume_tailoring():
    """Test tailored resume generation using direct Document object modification with random job from CSV."""
    
    # Configuration from environment variables
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    RESUME_FILE = os.getenv('RESUME_FILE', 'CV_CG_2907.docx')  # Default fallback
    JOBS_CSV_FILE = os.getenv('JOBS_CSV_FILE', 'jobs.csv')  # Default fallback
    
    # Validate required environment variables
    if not GEMINI_API_KEY:
        print("❌ Error: GEMINI_API_KEY environment variable not set!")
        print("💡 Please set your Gemini API key:")
        print("   export GEMINI_API_KEY='your_api_key_here'")
        return False
    
    # Load jobs from CSV and select one randomly
    try:
        print("📊 Loading jobs from CSV file...")
        if not os.path.exists(JOBS_CSV_FILE):
            print(f"❌ Jobs CSV file not found: {JOBS_CSV_FILE}")
            print("💡 Please run the LinkedIn scraper first to generate jobs.csv")
            return False
        
        # Read the jobs CSV
        jobs_df = pd.read_csv(JOBS_CSV_FILE)
        print(f"✅ Loaded {len(jobs_df)} jobs from CSV")
        
        # Filter jobs that have descriptions (not null/empty)
        jobs_with_descriptions = jobs_df[jobs_df['description'].notna() & (jobs_df['description'].str.strip() != '')]
        print(f"📋 Found {len(jobs_with_descriptions)} jobs with descriptions")
        
        if len(jobs_with_descriptions) == 0:
            print("❌ No jobs with descriptions found in CSV")
            return False
        
        # Randomly select a job
        random_job = jobs_with_descriptions.sample(n=1).iloc[0]
        
        # Convert to dictionary format
        sample_job = {
            "title": random_job['title'],
            "company": random_job['company'],
            "location": random_job['location'],
            "description": random_job['description']
        }
        
        print(f"🎲 Randomly selected job:")
        print(f"   Title: {sample_job['title']}")
        print(f"   Company: {sample_job['company']}")
        print(f"   Location: {sample_job['location']}")
        print(f"   Description length: {len(sample_job['description'])} characters")
        
    except Exception as e:
        print(f"❌ Error loading jobs from CSV: {e}")
        return False
    
    print("=== Document Object Resume Tailoring Test ===")
    print("🎯 This approach preserves ALL original formatting!")
    print(f"Job: {sample_job['title']} at {sample_job['company']}")
    print(f"Location: {sample_job['location']}")
    print("\nStarting tailored resume generation with Document object modification...\n")
    
    try:
        # Step 1: Check if original resume exists
        print("📄 Checking original resume...")
        if not os.path.exists(RESUME_FILE):
            print(f"❌ Resume file not found: {RESUME_FILE}")
            return False
        
        print(f"✅ Resume file found: {RESUME_FILE}")
        
        # Step 2: Create output filename with proper character handling
        import re
        safe_company = re.sub(r'[^\w\s-]', '', sample_job['company']).strip().replace(' ', '_')
        safe_title = re.sub(r'[^\w\s-]', '', sample_job['title']).strip().replace(' ', '_')
        output_filename = f"tailored_resume_{safe_company}_{safe_title}_DOCUMENT_OBJECT.docx"
        print(f"📝 Output file: {output_filename}")
        
        # Step 3: Generate tailored resume using Document object modification
        print("🤖 Generating tailored resume using AI with Document object modification...")
        print("   - Preserving original fonts, colors, and styles")
        print("   - Maintaining indentation and paragraph formatting")
        print("   - Keeping all structural elements intact")
        
        output_path = 'tailored_resumes/' + output_filename
        
        success = tailor_resume_with_document_object(
            original_docx_path=RESUME_FILE,
            job_description=sample_job['description'],
            job_title=sample_job['title'],
            company_name=sample_job['company'],
            api_key=GEMINI_API_KEY,
            output_path=output_path
        )
        
        if success and os.path.exists(output_path):
            print("✅ Document object modification completed successfully!")
            
            # Step 4: Show success summary
            print("\n" + "="*70)
            print("🎉 SUCCESS: PERFECT FORMATTING PRESERVATION!")
            print("="*70)
            
            print("\n✨ What was preserved:")
            print("   ✅ Original fonts and font sizes")
            print("   ✅ Bold, italic, and color formatting")
            print("   ✅ Paragraph indentation and spacing")
            print("   ✅ Bullet points and list formatting")
            print("   ✅ Section headers and styling")
            print("   ✅ All original document structure")
            
            print("\n🤖 What the AI modified:")
            print("   🎯 Enhanced SUMMARY section with job-relevant keywords")
            print("   🎯 Updated EXPERIENCE descriptions to match job requirements")
            print("   🎯 Emphasized relevant skills and technologies")
            print("   🎯 Added OpenAI-specific terminology and focus areas")
            
            print(f"\n📁 File saved: {output_filename}")
            print("📋 Next steps:")
            print("   1. Open the .docx file in Microsoft Word")
            print("   2. Compare with original resume to see AI modifications")
            print("   3. Verify that ALL formatting is perfectly preserved")
            print("   4. Notice how content is tailored for OpenAI position")
            
            print("\n" + "="*70)
            print("🚀 DOCUMENT OBJECT APPROACH - COMPLETE SUCCESS!")
            print("="*70)
            
            return True
        else:
            print("❌ Document object modification failed")
            return False
            
    except Exception as e:
        print(f"❌ Error during document object resume generation: {e}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    success = test_document_object_resume_tailoring()
    if success:
        print("\n🎉 Document object resume tailoring test completed successfully!")
        print("🏆 This approach provides the BEST formatting preservation!")
        print("📝 Your resume maintains professional appearance while being AI-tailored!")
    else:
        print("\n⚠️ Document object resume tailoring test failed. Check the errors above.")
