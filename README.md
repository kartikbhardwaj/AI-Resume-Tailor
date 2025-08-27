# LinkedIn Job Scraper & AI-Powered Resume Tailor

This project automates the process of finding relevant job opportunities on LinkedIn and tailoring your resume for each application using AI. It scrapes job postings based on your criteria, then leverages a Gemini-based language model to customize your resume to match the job description, aiming to improve your chances of passing through Applicant Tracking Systems (ATS).

## Features

- **LinkedIn Job Scraper**: Scrapes job listings from LinkedIn based on job title and location.
- **AI-Powered Resume Tailoring**: Uses a sophisticated AI model to analyze job descriptions and rewrite sections of your resume (Summary, Skills, Experience) to align with the requirements.
- **Formatting Preservation**: Modifies your `.docx` resume while keeping the original formatting, including fonts, colors, and layout, intact.
- **CSV Export**: Saves scraped job data to a `jobs.csv` file for easy tracking and review.
- **Automated Workflow**: Provides a simple-to-run script that orchestrates the entire process from scraping to resume generation.

## How It Works: The Workflow

1. **Scraping**: The script uses Selenium to browse LinkedIn and gather job postings that match your search query.
2. **Data Storage**: The details of each job (title, company, location, description, and link) are saved into `jobs.csv`.
3. **AI Analysis**: For each job, the script sends your original resume and the job description to an AI model.
4. **Content Generation**: The AI identifies key skills and experiences in the job description and suggests modifications to your resume to highlight your qualifications.
5. **Document Creation**: The script creates a new, tailored `.docx` resume for each job, applying the AI's suggestions while preserving your original formatting.
6. **Output**: The tailored resumes are saved in the `tailored_resumes/` directory.

## Setup and Installation

Follow these steps to get the project running on your local machine.

### Prerequisites

- Python 3.8 or higher
- Google Chrome browser installed

### 1. Clone the Repository

If you have git, you can clone the repository. Otherwise, you can download the source code as a ZIP file.

```bash
git clone <repository-url>
cd <repository-directory>
```

### 2. Create a Virtual Environment

It's recommended to use a virtual environment to manage project dependencies.

```bash
python -m venv venv
source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
```

### 3. Install Dependencies

Install all the required Python packages using the `requirements.txt` file.

```bash
pip install -r requirements.txt
```

### 4. Configure Your API Key

The script uses the Gemini API to tailor your resume. You'll need to get an API key from Google AI Studio.

1. Create a file named `.env` in the root of the project directory.
2. Add your API key to the `.env` file like this:

```
GEMINI_API_KEY="your_api_key_here"
```

## How to Use the Script

### Inputs

Before running the script, make sure you have the following:

- **Your Resume**: A `.docx` version of your resume in the project directory. The script is currently configured to use `CV_CG_2907.docx`, but you can change this in the script/env file.
- **Job Search Criteria**: Decide on the job title and location you want to search for.

### Running the Scraper and Resume Tailor

You can run the main script from your terminal.

```bash
python Linkedin_Scrapper.py
```

The script will then:

1. Scrape LinkedIn for jobs matching the predefined criteria.
2. Generate tailored resumes for each job found.
3. Log its progress in `scraping.log`.

### Outputs

After the script finishes, you will find:

- `jobs.csv`: A CSV file containing the details of all the scraped jobs.
- `tailored_resumes/`: A directory containing the customized `.docx` resumes, named in the format `{company_name}_{job_title}.docx`.

## Preparing Your Base Resume

To get the best results from the AI resume tailor, it's important to structure your base `.docx` resume correctly. The AI is designed to only modify specific sections, giving you full control over the rest of your resume.

**Sections Modified by the AI:**
The script will only make changes to the following sections:

- **Summary**: Your professional summary.
- **Technical Skills**: Your list of technical abilities.
- **Experience**: Your work history, specifically the latest and previous roles.

Any other sections (e.g., Education, Certifications, Projects) will be left untouched by the AI, so you can format them as you wish.

**How to Set Up Each Section:**

- **Summary Section**:

  - Write a clear and concise professional summary paragraph. This will be the base that the AI refines.
- **Technical Skills Section**:

  - List your technical skills. You can edit the content freely, but it's important to maintain a consistent format (e.g., using bullet points or comma-separated lists) so the AI can parse it correctly.
- **Experience Section**:

  - For each role you want the AI to edit, make sure to include your company, role, and a list of bullet points describing your accomplishments and responsibilities. The AI will use these bullet points as a base to tailor to the job description.

## Dependencies

- `selenium`
- `beautifulsoup4`
- `pandas`
- `requests`
- `python-docx`
- `python-dotenv`
- `dspy-ai`
- `docx2pdf`

## Important Notes & Caveats

- **Resume Format**: While the script is designed to work with various `.docx` resume formats, it performs best when the resume includes distinct sections for "Summary", "Skills", "Latest Experience", and "Previous Experience".
- **Expected Sections**: For the AI tailoring to function correctly, your resume must contain the sections mentioned above. The script specifically looks for these to make targeted improvements.
- **Experience Section Edits**: By default, the AI is configured to modify two experience sections (latest and previous). You can customize this by editing the prompt within the `get_gemini_reponse_dspy` function in `Linkedin_Scrapper.py` to fit your specific needs.

## Acknowledgements

The LinkedIn scraping portion of this project was adapted from the work of hossam-elshabory. A big thank you for their contribution to the open-source community.

- **Original Scraper**: [hossam-elshabory/LinkedIn-Job-Selenium-Scrapper](https://github.com/hossam-elshabory/LinkedIn-Job-Selenium-Scrapper)
