
# This script is for chunking out the text which was made from the scans of the
# guides. NOTE: There are some manual changes that have to be made to the plain
# text files for them to capture all the departments. You will have to do a
# manual count of the departments in each guide and then compare what is
# returned in this script and make changes to the text file where a department
# is missing. This script is the SECOND one to be run if you are starting from
# scratch.

# SEBASTIAN, When we first worked on this I was younger and dumber and so I 
# didn't take some obvious steps that I should have. The first and most stupid 
# mistake I made was not just converting all the text to lower case. That would
# have saved me so much time. 

import os               # general file and directory utilities
import re               # regular expressions
import pandas as pd     # pandas data frames
import silenus as s     # custom functions

# These are common errors that I want to edit out
my_dict = {'—': '-',
'Ethnography\s\(Anthropology\)': 'Ethnography',
'UniverSIty': 'University', 'Äî': ''}


# loads very long dictionary from text file for standardizing department names
with open('path-to/status-and-subfield/data/dept_standard_dict.txt','r') as inf:
    dept_standard_dict = eval(inf.read())

target_dir = 'data/plain_text'

faculty_df = pd.DataFrame()

for i in sorted(os.listdir(target_dir), reverse=True):

    #path to the text file of the guide generated with pytesseract
    with open (target_dir + '/' + i, "r") as f:
        content = f.read()
        year_name = re.match('\d{4}', i)[0]

        for key in my_dict.keys():
            content_new = re.sub(key, my_dict[key], content)
            # getting department attributes for every department in the Guide

            #pattern = '(\n\s(\w|\s|-|,|&|\')+\n)((Human and Community Resource Development/Rural Sociology Program|Global and Sociocultural Studies|Mailman School of Public Health/Sociomedical Sciences|Division of Sociology and Anthropology|Graduate Center for Social and Public Policy|City, Culture, and Community Program|Sociology|PhD Program in Sociology|Sociology and Anthropology|Sociology Department|School of|Department[s]?)(.*?))(Affiliated and Joint Appointments, Part-Time and Emeritus Faculty:)'

            # long and fragile Regular Expression for carving up the text file
            # it might require tweaking as is obvious from an older version 
            # immediately above this line (#45)
            pattern = '(\n\s(\w|\s|-|,|&|\')+\n)((Human and Community Resource Development/Rural Sociology Program|Global and Sociocultural Studies|Mailman School of Public Health/Sociomedical Sciences|Division of Sociology and Anthropology|Graduate Center for Social and Public Policy|City, Culture, and Community Program|Sociology|PhD Program in Sociology|Sociology and Anthropology|Sociology Department|School of|Department[s]?)(.*?))(Affiliated and Joint Appointments, Part-Time and Emeritus Faculty:|Affiliated and Joint Appointments, Part-Time, and Emeritus Faculty:|Affiliated and Joint Appointments, Part-Time, and Emeritus Faculty:|PhDs Awarded in 20[0-9][0-9]-20[0-9][0-9]:|PhDs Awarded 20[0-9][0-9]-20[0-9][0-9]:)'

            dept_results = re.findall(pattern, content_new, flags=re.MULTILINE|re.DOTALL)

            dept_df = pd.DataFrame(dept_results, columns =['dept_name', '1','type_1', '3', 'dept_contents', '5'])
            dept_df = dept_df.drop(columns=['1', '3', '5'])

            dept_name = dept_df['dept_name']           # name of the department
            dept_type = dept_df['type_1']              # specific department type
            dept_contents = dept_df['dept_contents']   # the contents of department entry in the guide

            # getting faculty and faculty attributes
            # this regex is for finding faculty and their interests
            pattern = r'^(.+)\s?\((.+),\s(.+)\s?(\d{4})?\)\s?((\w|\s|,|\/|\(|\)|-|\'|\&|\n)+)?:?(.*?)(;|:)((\w|\s|\/|\,|\n)+)\.$'
            current_dept = []       # current dept of employment as of guide year
            faculty_name = []       # faculty members name
            faculty_degree = []     # highest degree achieved, some masters only
            source_group = []       # source phd university and year, to be split later
            interests = []          # research interests
            position = []           # current position in department i.e. assisstant, associate, full, instructor, etc.

            #for index position and name, in department names
            for idx, i in enumerate(dept_name):

                #dept faculty, is matched by specified pattern
                dept_faculty = re.findall(pattern, dept_contents[idx], flags=re.MULTILINE)
                for j in dept_faculty:
                    current_dept.append(dept_name[idx])
                    faculty_name.append(j[0].strip())
                    faculty_degree.append(j[1].strip())
                    source_group.append(j[2].strip())
                    interests.append(j[4].strip())
                    position.append(j[8].strip())

            clean_interests = s.sliceInterests(interests)

            #cleaning the department names
            for idx, i in enumerate(current_dept):

                temp_name = s.cleanNewlineMeta(i)
                current_dept[idx] = re.sub(r'\b\d+\b', '', temp_name).strip() # for getting rid of page numbers

            # splitting source_phd into where the faculty got their phd and when
            source_phd = []     # phd granting institution
            phd_year = []       # year phd granted

            regex_numbers = '\d+' # for finding source_groups with years in them

            pattern = '(.+),?\s?(\d{4})'

            pattern_no_year = '(.+)' # for source groups with no year

            pattern_no_name = '^\d{4}$' # for source_groups with no university name

            for i in source_group:
                match = re.search(pattern, i)
                if match != None:
                    source_phd.append(match.group(1).strip())
                    phd_year.append(match.group(2).strip())
                else:
                    match = re.search(pattern_no_name, i)
                    if match != None:
                        phd_year.append(match.group().strip())
                        source_phd.append('None')
                    else:
                        match = re.search(pattern_no_year, i)
                        source_phd.append(match.group().strip())
                        phd_year.append('None')

            temp_faculty_df = pd.DataFrame(list(zip(faculty_name,
                                                current_dept,
                                                source_phd, phd_year,
                                                faculty_degree,
                                                clean_interests,
                                                position)),
                                            columns =['faculty_name',
                                                      'current_dept',
                                                      'source_dept',
                                                      'phd_year',
                                                      'highest_degree',
                                                      'interests',
                                                      'position'])

            temp_faculty_df["year_observed"] = int(year_name)

            faculty_df = faculty_df.append(temp_faculty_df)

            s.standardizeDept(temp_faculty_df["source_dept"])

            dept_df.to_csv(r'data/base/' + year_name + '_dept_df.csv', index = False)

            temp_faculty_df.to_csv(r'data/base/' + year_name + '_faculty_df.csv', index = False)