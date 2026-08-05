# Step 1: import libraries 
import requests
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns 
import json
import time 
import html
from collections import Counter
from datetime import datetime


# Set pandas to show all rows and columns
pd.set_option('display.max_rows', 100)
pd.set_option('display.max_columns', 9)
pd.set_option('display.max_colwidth', 50)

#--------------------------------------------#

# ## first we check if the web allows scraping
# #Check robots.txt first
# robots_url = 'https://remoteok.com/robots.txt'

# response = requests.get(
#     robots_url,
#     headers={'User-Agent': 'Mozilla/5.0'}
# )
# print('robots.txt content:')
# print('-'*50)
# print(response.text)
# print()
# print('Status code:', response.status_code)

#--------------------------------------------#
print('Step 2: Fetching the data from the API')
## we will be using API endpoint 
api_url=  'https://remoteok.com/api'

# identifing the user with the user agent 
headers={ 'User-Agent': 'Mozilla/5.0 (Educational project -job market analysis)'
}

#--------------------------------------------#
# now fetching the data
#time.sleep(2) 

response = requests.get(api_url, headers= headers)
print('Status code:', response.status_code)

if response.status_code==200:
    data = response.json() # we will press the data to json
    jobs = data[1:] # getting the data when 0 is the headers 
    print(f'total data fetched:{len(jobs)}')
    print()
    print('Sample of first job:')
    print(json.dumps(jobs[0], indent=2))
else:
    print('result faild')
print('---------------------------------------------------')
# step 3 building the dataframe 
print(' Step 3 - Building the dataframe ')
# we will extract the feilds 
job_list=[]
for job in jobs:
    job_list.append({
        'id':          job.get('id', ''),
        'date':        job.get('date', ''),
        'company':     job.get('company', ''),
        'position':    job.get('position', ''),
        'tags':        job.get('tags', []),
        'location':    job.get('location', ''),
        'salary_min':  job.get('salary_min', 0),
        'salary_max':  job.get('salary_max', 0),
        'url':         job.get('url', '')

    })

print('loading the data into a dataframe')
## loading the data after extracting it 
df= pd.DataFrame(job_list)
print('The dataframe shape is ',df.shape)
print()
print('number of columns', df.columns.to_list())
print()
print('  THE FIRST 5 ROWS')
print(df.head())    

 
print('--------------------------------------------------')
## Data exploration and info
print(' Step 3 - Data Exploration and information ')
print('missing values:')
print(df.isnull().sum()) 
print()
print('Tags sample (first 5):')
print(df['tags'].head())

print('--------------------------------------------------')

## step 4 cleaning the data
print(' Step 4 - Data Cleaning')
print('data befor cleaning',df.shape)
print()

# 1- converting the date column to datetime format
df['date']=pd.to_datetime(df['date'], utc=True)
df['date']=df['date'].dt.date

# 2- clean the location column
df['location']=df['location'].str.strip()
df['location']=df['location'].str.replace(',$', '', regex= True)
df['location']=df['location'].replace('', ' Remote')
#print(df['location'].head(10))

# 3- Remove fake/test job listings
# Remove jobs with Lorem ipsum descriptions and jobs with 'Jop' typo in position
df_clean= df[~df['position'].str.contains(
    'Jop|Lorem|test|Test', 
    case=False, na=False)].copy()
print(f' Fake listings removed: {len(df) - len(df_clean)} rows')

# clean company and postion columns text
df_clean['position']= df_clean['position'].str.strip()
df_clean['company']= df_clean['company'].str.strip()
df_clean['position'] = df_clean['position'].apply(html.unescape)

print('---------------------------------------------------')
# 4- we remove jobs with empty tags
df_clean= df_clean[df_clean['tags'].apply(lambda x: len(x) > 0)].copy()
print(f'✅ Jobs with no tags removed')
all_tags = []
for tag_list in df_clean['tags']:
    for tag in tag_list:
        all_tags.append(tag)
print(f"Total tags collected: {len(all_tags)}")
print(all_tags[:10])

print('---------------------------------------------------')
# 5- Fix the unrealistic outlier salary first (we zerod them )
print(df_clean['salary_min'].describe())
print()
print(df_clean['salary_max'].describe())
df_clean.loc[df_clean['salary_min'] > 500000, ['salary_min', 'salary_max']] = 0
print(df_clean[df_clean['salary_min'] > 500000][['position', 'company', 'salary_min', 'salary_max', 'url']])
#  add salary avalable flag true or false
# we include jobs that include salary information in either the min or max salary columns
df_clean['has_salary'] = ((df_clean['salary_min'] > 0) | (df_clean['salary_max'] > 0))


print('---------------------------------------------------')
print()
print('data after cleaning:', df_clean.shape)
print(f'the rows removed:{len(df)-len(df_clean)}')
print(f'data retained {round((len(df_clean)/len(df)*100),2)}%')
print()
print('jobswith salary information:', df_clean['has_salary'].sum())
print('jobs without salary information:', len(df_clean)-df_clean['has_salary'].sum())
print ()
print('Sample of cleaned data:')
print(df_clean[['position', 'company', 
                'location', 'date', 
                'has_salary']].head(5))

print('---------------------------------------------------')
# step 5- (EDA)
# 1- Most in-demand skills/tags
print('Most in-demand skills/tags')
print(' Step 5 - Exploratory Data Analysis (EDA)')
tag_counts = Counter(all_tags)
print(tag_counts.most_common(10))
print()

#2- Most common job titles
print('Most common job titles')
print(df_clean['position'].value_counts().head(10))
print()

# 3- what are the top companies hiring
print('Top companies hiring')
print(df_clean['company'].value_counts().head(10))
print()

# 4-Remote vs location jobs
print('Remote vs location jobs')
print(df_clean['location'].value_counts().head(10))
print()

# 5- salary distribution
print('Salary distribution')
print(df_clean[df_clean['has_salary']== True]['salary_min'].describe())
print(df_clean['has_salary'].sum())
print()

#6- Jobs posted by date trend 
print('Jobs posted by date trend')
print(df_clean['date'].value_counts().sort_index())
print()

print('---------------------------------------------------')
# step 6- Visualizations
# chart1: what are the top 10 job title?  
print(' chart1: what are the top 10 job title')
top_positions = df_clean['position'].value_counts().head(10)

plt.figure(figsize=(10, 6))
top_positions.plot(kind='barh')
plt.xlabel('Number of Listings')
plt.title('Top 10 Job Titles')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('top_10_job_titles.png')
plt.show()

#CHART 2: what are top skills/tags ?
print(' chart2: Top skills/tags distribution')
top_20tags = dict(tag_counts.most_common(10))
top_20_series= pd.Series(top_20tags)

top_20_series.plot(kind='barh')
plt.xlabel('Number of Listings')
plt.title('Top 20 Most In-Demand Skills')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('top_20_skills.png')
plt.show()

#CHART 3: what are top hiring companies?
print(' chart3: Top hiring companies')
top_companies= df_clean['company'].value_counts().head(10)

plt.figure(figsize=(10, 6))
top_companies.plot(kind='barh')
plt.xlabel('Number of Listings')
plt.title('Top 10 Hiring Companies')
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig('top_10_hiring_companies.png')  
plt.show()

#CHART 4: Salary distribution
print(' chart4: Salary distribution')
salary_data = df_clean[df_clean['has_salary']]['salary_min']

if len(salary_data) >= 10:
    plt.figure(figsize=(10, 6))
    plt.hist(salary_data, bins=10, edgecolor='black')
    plt.xlabel('Minimum Salary ($)')
    plt.ylabel('Number of Listings')
    plt.title('Salary Distribution')
    plt.tight_layout()
    plt.savefig('salary_distribution.png')
    plt.show()
else:
    print(f"⚠️ Only {len(salary_data)} listings have salary data — too few for a meaningful histogram. Skipping chart.")



#CHART 5: job posting over time 
print (' chart5: job posting over time ') 
jobs_by_date = df_clean['date'].value_counts().sort_index()

plt.figure(figsize=(10,6))
jobs_by_date.plot(kind='line', marker='o')
plt.xlabel('Date')
plt.ylabel('Number of Listings')
plt.title('Job Listings Over Time') 
plt.tight_layout()
plt.savefig('job_listings_over_time.png')
plt.show()


tech_keywords = 'data|python|engineer|developer|analyst'
tech_jobs = df_clean[df_clean['position'].str.contains(tech_keywords, case=False, na=False)]
print(f"Tech/data-related listings: {len(tech_jobs)} out of {len(df_clean)}")
print(tech_jobs['position'].value_counts())

print('---------------------------------------------------')
# step 7- Save the cleaned data to a CSV file
print(' Step 7 - Save the cleaned data to a excel file')

df_clean.to_csv('remoteok_jobs_cleaned.csv', index=False)
print("Saved cleaned data to remoteok_jobs_cleaned.csv")
with pd.ExcelWriter('job_market_analysis_summary.xlsx') as writer:
    df_clean['position'].value_counts().head(10).to_frame('count').to_excel(writer, sheet_name='Top Job Titles')
    pd.Series(dict(tag_counts.most_common(20)), name='count').to_excel(writer, sheet_name='Top Skills')
    df_clean['company'].value_counts().head(10).to_frame('count').to_excel(writer, sheet_name='Top Companies')
    jobs_by_date.to_frame('count').to_excel(writer, sheet_name='Jobs Over Time')

print("Saved analysis summary to job_market_analysis_summary.xlsx")


