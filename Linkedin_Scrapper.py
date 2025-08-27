# Import necessary packages for web scraping and logging
import time
import logging
import csv
import os
import re
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from bs4 import BeautifulSoup
import requests
import pandas as pd
from docx import Document
from docx.shared import RGBColor, Pt
import dspy
from docx2pdf import convert
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas

# Load environment variables from .env file
try:
    from dotenv import load_dotenv
    load_dotenv()
    print("✅ Environment variables loaded from .env file")
except ImportError:
    print("💡 Install python-dotenv for .env file support: pip install python-dotenv")
except Exception as e:
    print(f"⚠️ Could not load .env file: {e}")

# Configure logging settings
logging.basicConfig(filename="scraping.log", level=logging.INFO)


def scrape_single_linkedin_job(job_url: str) -> list:
    """
    Scrape a single LinkedIn job posting from a direct job URL.

    Parameters
    ----------
    job_url : str
        The direct LinkedIn job posting link.

    Returns
    -------
    list of dict
        A list containing a single dictionary with keys:
        'title', 'company', 'location', 'link', 'description'.
    """
    logging.info(f"Starting LinkedIn scrape for job link: {job_url}")

    # Set up Chrome options
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    driver = webdriver.Chrome(options=options)

    jobs = []

    try:
        # Open the job link directly
        driver.get(job_url)

        # Wait for the job title to load
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located(
                (By.CLASS_NAME, "top-card-layout__title")
            )
        )

        # Create BeautifulSoup object
        soup = BeautifulSoup(driver.page_source, "html.parser")

        # Extract job details
        try:
            job_title = soup.find("h1", class_="top-card-layout__title").text.strip()
        except AttributeError:
            job_title = None

        try:
            job_company = soup.find("a", class_="topcard__org-name-link").text.strip()
        except AttributeError:
            # Some listings use a different span for company name
            company_span = soup.find("span", class_="topcard__flavor")
            job_company = company_span.text.strip() if company_span else None

        try:
            job_location = soup.find("span", class_="topcard__flavor topcard__flavor--bullet").text.strip()
        except AttributeError:
            job_location = None

        try:
            job_description = soup.find(
                "div", class_="description__text description__text--rich"
            ).text.strip()
        except AttributeError:
            job_description = None
            logging.warning("Could not find job description.")

        # Append to jobs list (keeping same output format)
        jobs.append(
            {
                "title": job_title,
                "company": job_company,
                "location": job_location,
                "link": job_url,
                "description": job_description,
            }
        )

        logging.info(f'Scraped "{job_title}" at {job_company} in {job_location}')

    except Exception as e:
        logging.error(f"An error occurred while scraping job: {str(e)}")

    finally:
        driver.quit()

    return jobs


def scrape_linkedin_jobs(job_title: str, location: str, pages: int = None, sec_epoch: int = 86400) -> list:
    """
    Scrape job listings from LinkedIn based on job title and location.

    Parameters
    ----------
    job_title : str
        The job title to search for on LinkedIn.
    location : str
        The location to search for jobs in on LinkedIn.
    pages : int, optional
        The number of pages of job listings to scrape. If None, all available pages will be scraped.

    Returns
    -------
    list of dict
        A list of dictionaries, where each dictionary represents a job listing
        with the following keys: 'job_title', 'company_name', 'location', 'posted_date',
        and 'job_description'.
    """

    # Log a message indicating that we're starting a LinkedIn job search
    logging.info(f'Starting LinkedIn job scrape for "{job_title}" in "{location}"...')

    # Sets the pages to scrape if not provided
    pages = pages or 1

    # Set up Chrome options to maximize the window
    options = webdriver.ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")

    # Initialize the web driver with the Chrome options
    driver = webdriver.Chrome(options=options)

    # Navigate to the LinkedIn job search page with the given job title and location
    driver.get(
        f"https://www.linkedin.com/jobs/search/?f_TPR=r{sec_epoch}&keywords={job_title}&location={location}" # coded for only past 24 hours
    )

    # Scroll through the first 50 pages of search results on LinkedIn
    for i in range(pages):

        # Log the current page number
        logging.info(f"Scrolling to bottom of page {i+1}...")

        # Scroll to the bottom of the page using JavaScript
        driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")

        try:
            # Wait for the "Show more" button to be present on the page
            element = WebDriverWait(driver, 5).until(
                EC.presence_of_element_located(
                    (By.XPATH, "/html/body/div[1]/div/main/section[2]/button")
                )
            )
            # Click on the "Show more" button
            element.click()

        # Handle any exception that may occur when locating or clicking on the button
        except Exception:
            # Log a message indicating that the button was not found and we're retrying
            logging.info("Show more button not found, retrying...")

        # Wait for a random amount of time before scrolling to the next page
        time.sleep(random.choice(list(range(3, 7))))

    # Scrape the job postings
    jobs = []
    soup = BeautifulSoup(driver.page_source, "html.parser")
    job_listings = soup.find_all(
        "div",
        class_="base-card relative w-full hover:no-underline focus:no-underline base-card--link base-search-card base-search-card--link job-search-card",
    )

    try:
        for job in job_listings:
            # Extract job details

            # job title
            job_title = job.find("h3", class_="base-search-card__title").text.strip()
            # job company
            job_company = job.find(
                "h4", class_="base-search-card__subtitle"
            ).text.strip()
            # job location
            job_location = job.find(
                "span", class_="job-search-card__location"
            ).text.strip()
            # job link
            apply_link = job.find("a", class_="base-card__full-link")["href"]

            # Navigate to the job posting page and scrape the description
            driver.get(apply_link)

            # Sleeping randomly
            time.sleep(random.choice(list(range(5, 11))))

            # Use try-except block to handle exceptions when retrieving job description
            try:
                # Create a BeautifulSoup object from the webpage source
                description_soup = BeautifulSoup(driver.page_source, "html.parser")

                # Find the job description element and extract its text
                job_description = description_soup.find(
                    "div", class_="description__text description__text--rich"
                ).text.strip()

            # Handle the AttributeError exception that may occur if the element is not found
            except AttributeError:
                # Assign None to the job_description variable to indicate that no description was found
                job_description = None

                # Write a warning message to the log file
                logging.warning(
                    "AttributeError occurred while retrieving job description."
                )

            # Add job details to the jobs list
            jobs.append(
                {
                    "title": job_title,
                    "company": job_company,
                    "location": job_location,
                    "link": apply_link,
                    "description": job_description,
                }
            )
            # Logging scrapped job with company and location information
            logging.info(f'Scraped "{job_title}" at {job_company} in {job_location}...')

    # Catching any exception that occurs in the scrapping process
    except Exception as e:
        # Log an error message with the exception details
        logging.error(f"An error occurred while scraping jobs: {str(e)}")

        # Return the jobs list that has been collected so far
        # This ensures that even if the scraping process is interrupted due to an error, we still have some data
        return jobs

    # Close the Selenium web driver
    driver.quit()

    # Return the jobs list
    return jobs


def get_gemini_reponse_dspy(api_key: str, original_resume_content: str, job_description: str, job_title: str, company_name: str):
    
    lm = dspy.LM("gemini/gemini-2.5-flash", api_key=api_key, max_tokens=400000)
    dspy.configure(lm=lm, max_tokens=400000)
    
    class custom_resume(dspy.Signature):
        """
        You are an expert resume writer. Your aim is to maximize the ATS score of the resume. You need to tailor a resume for a specific job posting.
        
        RESUME SECTIONS TO MODIFY:
        1. SUMMARY - Professional summary paragraph
        2. SKILLS - Technical skills and technologies
        3. Latest Experience - Data Scientist role experience
        4. Previous Experience - Previous role experience
        
        INSTRUCTIONS:
        Provide 4-6 specific text replacements targeting each section.

        REQUIREMENTS:
        1. Find text snippets from the original resume (10-50 words each)
        2. Enhance each snippet with job-relevant keywords and technologies
        3. Modify at least one item from each section: Summary, Skills, Latest Experience, Previous Experience
        4. DO NOT change personal info, contact details, or education
        5. Match the job requirements with relevant experience modifications
        6. Keep the professional tone and formatting style. 
        7. Feel free to add only keywords to skills section to maximize ATS score.

        CRITICAL:
        1. Strictly keep the keys as original text. Downstream tasks wants original text as keys and modified text as values for all output. 
        2. Don't try to show in me as new grad in resume ever even if role is for new grad.
        3. Do not change my position, I am a Data Scientist no more seniority than that.
        4. Do not ever change the number of years of experience. 
        5. Don't change any numbers from the input text. 
        6. Do not add any sentences to skills section.
        
        """
        original_resume_content: str = dspy.InputField( description="Original resume content")
        job_description: str = dspy.InputField(description="Job description")
        job_title: str = dspy.InputField(description="Job title")
        company_name: str = dspy.InputField(description="Company name")
        modified_summary: dict[str, str] = dspy.OutputField(description="Modified professional summary for new resume with key as original_resume_content and value as modified text")
        modified_latest_experience: list[dict[str, str]] = dspy.OutputField(description="List of experience bullet points for latest experience for new resume with key as original bullet point and value as modified bullet point")
        modified_previous_experience: list[dict[str, str]] = dspy.OutputField(description="List of experience bullet points for previous experience for new resume with key as original bullet point and value as modified bullet point")
        modified_skills: list[dict[str, str]] = dspy.OutputField(description="List of skills for new resume with key as original skill and value as modified skill")
        ATS_score_original_resume_contnet: float = dspy.OutputField(description="ATS score of original resume content when compared with Job description. Score ranges between 0.00 to 100.00 with higher number meaning higher similarity")
        ATS_score_modified_resume_contnet: float = dspy.OutputField(description="ATS score of modified resume content when compared with Job description. Score ranges between 0.00 to 100.00 with higher number meaning higher similarity")

    module = dspy.Predict(custom_resume)
    logging.info(f"=== Passing Resume text as  ============ \n {original_resume_content} \n")
    logging.info(f"=== Passing Job description as  ============ \n {job_description} \n")
    logging.info(f"=== Passing Job title as  ============ \n {job_title} \n")
    logging.info(f"=== Passing Company name as  ============ \n {company_name} \n")
    response = module(
        original_resume_content=original_resume_content,
        job_description=job_description,
        job_title=job_title,
        company_name=company_name,
    )
    logging.info(f"=== AI Response as  ============ \n {response} \n")
    return response


def save_job_data(data: list) -> None:
    """
    Save job data to a CSV file.

    Args:
        data: A list of dictionaries containing job data.

    Returns:
        None
    """

    # Create a pandas DataFrame from the job data list
    df = pd.DataFrame(data)

    # Save the DataFrame to a CSV file without including the index column
    df.to_csv("jobs.csv", index=False)

    # Log a message indicating how many jobs were successfully scraped and saved to the CSV file
    logging.info(f"Successfully scraped {len(data)} jobs and saved to jobs.csv")


def tailor_resume_with_document_object(original_docx_path: str, job_description: str, job_title: str, company_name: str, api_key: str, output_path: str) -> bool:
    """
    Use AI to tailor a resume by directly modifying the Document object.
    This preserves ALL original formatting, indentation, styles, fonts, and colors.
    
    Args:
        original_docx_path: Path to the original resume .docx file
        job_description: The job description to tailor the resume for
        job_title: The job title
        company_name: The company name
        api_key: Gemini API key
        output_path: Path where to save the tailored resume
    
    Returns:
        True if successful, False otherwise
    """
    try:
        # Load the original document
        doc = Document(original_docx_path)
        
        # Extract text content for AI analysis while preserving document structure
        original_text = "\n".join([paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()])
        
        # Get AI suggestions for content modifications
        ai_response = get_gemini_reponse_dspy(api_key, original_text, job_description, job_title, company_name)
        modifications_applied = 0
        # Parse AI response and apply modifications
        import json
        try:
            logging.info(f"=== RESUME MODIFICATIONS FOR {job_title} at {company_name} ===")
            # tackle professional summary
            ai_response_summary = ai_response['modified_summary']
            for original, modified in ai_response_summary.items():
                # find the original summary in the document
                for paragraph in doc.paragraphs:
                    if original.lower() in paragraph.text.lower():
                        # Replace text while preserving formatting
                        for run in paragraph.runs:
                            if original.lower() in run.text.lower():
                                # Log the change before applying it
                                logging.info(f"CHANGE {modifications_applied + 1}:")
                                logging.info(f"BEFORE: {original}")
                                logging.info(f"AFTER:  {modified}")
                                logging.info(f"---")
                                run.text = run.text.replace(original, modified)
                                modifications_applied += 1
                                break
                        break
            
            # tackle skills
            ai_response_skills = ai_response['modified_skills']
            for ai_resp in ai_response_skills:
                for original, modified in ai_resp.items():
                    # find the original skills in the document
                    for paragraph in doc.paragraphs:
                        if original.lower() in paragraph.text.lower():
                            # Replace text while preserving formatting
                            for run in paragraph.runs:
                                # print(run.text)
                                if original.lower() in run.text.lower():
                                    # Log the change before applying it
                                    logging.info(f"CHANGE {modifications_applied + 1}:")
                                    logging.info(f"BEFORE: {original}")
                                    logging.info(f"AFTER:  {modified}")
                                    logging.info(f"---")
                                    run.text = run.text.replace(original, modified)
                                    modifications_applied += 1
                                    break
                            break

            #tackle latest experience
            ai_response_latest_experience = ai_response['modified_latest_experience']
            for ai_resp in ai_response_latest_experience:
                for original, modified in ai_resp.items():
                    # find the original latest experience in the document
                    for paragraph in doc.paragraphs:
                        if original.lower() in paragraph.text.lower():
                            # Replace text while preserving formatting
                            for run in paragraph.runs:
                                if original.lower() in run.text.lower():
                                    # Log the change before applying it
                                    logging.info(f"CHANGE {modifications_applied + 1}:")
                                    logging.info(f"BEFORE: {original}")
                                    logging.info(f"AFTER:  {modified}")
                                    logging.info(f"---")
                                    run.text = run.text.replace(original, modified)
                                    modifications_applied += 1
                                    break
                            break
                    
            #tackle previous experience
            ai_response_previous_experience = ai_response['modified_previous_experience']
            for ai_resp in ai_response_previous_experience:
                for original, modified in ai_resp.items():
                    # find the original previous experience in the document
                    for paragraph in doc.paragraphs:
                        if original.lower() in paragraph.text.lower():
                            # Replace text while preserving formatting
                            for run in paragraph.runs:
                                if original.lower() in run.text.lower():
                                    # Log the change before applying it
                                    logging.info(f"CHANGE {modifications_applied + 1}:")
                                    logging.info(f"BEFORE: {original}")
                                    logging.info(f"AFTER:  {modified}")
                                    logging.info(f"---")
                                    run.text = run.text.replace(original, modified)
                                    modifications_applied += 1
                                    break
                            break
                    
            logging.info(f"=== SUMMARY: Applied {modifications_applied} modifications to resume ===")
        
        except:
            logging.warning(f"============== Parsing failed for {job_title} =============")
        
        # Save the modified document
        doc.save(output_path)
        logging.info(f"Successfully created tailored resume: {output_path}")
        return True, output_path, ai_response['ATS_score_original_resume_contnet'], ai_response['ATS_score_modified_resume_contnet']
        
    except Exception as e:
        logging.error(f"Error tailoring resume for {job_title} at {company_name}: {str(e)}")
        return False, '', 0.0, 0.0


# def convert_with_python_docx(input_file, output_file):
#     # Read the .docx file
#     doc = Document(input_file)
#     full_text = []
#     for para in doc.paragraphs:
#         full_text.append(para.text)

#     # Generate PDF
#     pdf = canvas.Canvas(output_file, pagesize=letter)
#     textobject = pdf.beginText(40, 750)
#     for line in full_text:
#         textobject.textLine(line)
#         if textobject.getY() < 50:
#             pdf.drawText(textobject)
#             pdf.showPage()
#             textobject = pdf.beginText(40, 750)
#     pdf.drawText(textobject)
#     pdf.save()

# import subprocess


# def convert_with_unoconv(input_file, output_file):
#     subprocess.call(['unoconv', '-f', 'pdf', '-o', output_file, input_file])


if __name__ == "__main__":
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')
    
    # Search mode
    SINGLE_JOB_MODE = bool(os.getenv('SINGLE_JOB_MODE', 'FALSE'))
    JOB_LINK = os.getenv('JOB_LINK', '')

    # File paths
    RESUME_FILE = os.getenv('RESUME_FILE', 'CV_CG_2907.docx')  # Default fallback
    JOBS_CSV_FILE = os.getenv('JOBS_CSV_FILE', 'jobs.csv')  # Default fallback
    
    # Job search parameters
    JOB_TITLE=os.getenv('JOB_TITLE', 'Data Scientist')
    LOCATION=os.getenv('LOCATION', 'US')
    PAGES_TO_SCRAPE=os.getenv('PAGES_TO_SCRAPE', 1)
    SEC_EPOCH = os.getenv('SEC_EPOCH', 86400)

    # Output directory for tailored resumes
    OUTPUT_DIR=os.getenv('OUTPUT_DIR', 'tailored_resumes')

    if SINGLE_JOB_MODE and JOB_LINK:
        jobs = scrape_single_linkedin_job(job_url=JOB_LINK)
    else:
        jobs = scrape_linkedin_jobs(job_title=JOB_TITLE, location=LOCATION, pages=PAGES_TO_SCRAPE, sec_epoch=SEC_EPOCH)

    final_jobs = []
    for j in jobs:
        safe_company = re.sub(r'[^\w\s-]', '', j['company']).strip().replace(' ', '_')
        safe_title = re.sub(r'[^\w\s-]', '', j['title']).strip().replace(' ', '_')
        output_filename = f"CV_{safe_company}_{safe_title}.docx"
        output_path = OUTPUT_DIR + '/' + output_filename
        
        success, output_path_resume, ATS_score_original_resume_contnet,  ATS_score_modified_resume_contnet = tailor_resume_with_document_object(
            original_docx_path=RESUME_FILE,
            job_description=j['description'],
            job_title=j['title'],
            company_name=j['company'],
            api_key=GEMINI_API_KEY,
            output_path=output_path
        )

        j['ATS_score_original_resume_contnet'] = ATS_score_original_resume_contnet
        j['ATS_score_modified_resume_contnet'] = ATS_score_modified_resume_contnet
        j['output_path'] = output_path_resume

        final_jobs.append(j)

        # convert docx to pdf
        # convert(output_path, output_path.replace('.docx', '.pdf'))
        # convert("my_docx_folder/") # to convert all files to pdf

        if success and os.path.exists(output_path):
            print("✅ Document object modification completed successfully!")
            print(f"\n📁 File saved: {output_filename}")
            print("\n" + "="*70)
            print("🚀 DOCUMENT OBJECT APPROACH - COMPLETE SUCCESS!")
            print("="*70)
        else:
            print("❌ Document object modification failed")

    if SINGLE_JOB_MODE and JOB_LINK:
        print(final_jobs)
    else:
        save_job_data(final_jobs)