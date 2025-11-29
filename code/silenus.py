import re
import os
import pandas as pd

def setPath():
    '''
    Changes path to project directory
    '''
    os.chdir('path-to/status-and-subfield') # this to path/to/directory/soc_of_soc

def mergeDict(dict1, dict2):
    '''
    The following code is for merging two dictionaries, merging on the first
    dictionary's values and the second dictionary's keys, then updating the
    second dictionary with the new key value pairs. I wrote it for updating
    the complete dictionary of standard university names, but needed to add
    an older dictionary I wrote for standardizing the names to standard
    abbreviations rather than full names. I think it is sort of like a left
    or right join in SQL.
    '''
    for key, value in dict1.items():
        if value not in dict2.keys():
            print('not found')

        if value in dict2.keys():
            print(key + ' : ' + dict2[value])
            dict2[key]= dict2[value]
        return dict2


def cleanTargetInterests(list_entry, target_string, delimiter):
    '''
    this function is for slicing strings in a list to yield a list of
    empty_lists. the function first finds the 'target_string' before slicing
    on the given 'delimiter' and most typically run over a string which should
    be a comma delimited list. These strings are almost always in a list of
    strings, thus the argument 'list_entry'.
    '''
    pattern = r'\n+' #for cleaning out extraneous new line metacharachters
    replacement = ' ' #replacement string for above new line metacharachters

    empty_list = [] #for appending newly delimited interests from raw string

    first_position = list_entry.find(target_string)

    last_position = first_position + len(target_string)

    cleaned_target = list_entry[first_position:(last_position)]

    empty_list.append(cleaned_target.strip())

    list_entry = list_entry.replace(target_string, '', 1)

    for j in list_entry.split(delimiter):
        new_name = re.sub(pattern, replacement, j)
        empty_list.append(new_name.strip())

    if '' in empty_list: empty_list.remove('')


    return empty_list

def cleanNewlineMeta(string):
    '''
    This function is for cleaning out extraneous newline (\n) metacharacters
    from strings
    '''
    pattern = r'\n+' #for cleaning out extraneous new line metacharachters
    replacement = ' ' #replacement string for above new line metacharachters
    clean_string = re.sub(pattern, replacement, string)

    return clean_string


def sliceInterests(ListToSlice):

    '''
    This function is for splitting up a list of research interests which has to
    be done often as the list of lists often gets converted back into a string.
    It removes characters and targeted strings (using the cleanTargetInterest
    function) before delimiting the list on commas, returning a cleaned list of
    lists with string entries for each individual faculty research interest.
    '''

    interests = ListToSlice
    pattern = r'\[|\]|\''
    replacement = ''
    for idx, i in enumerate(interests):
        if re.search(pattern, i) == None:
            pass
        else:
            clean_interest = re.sub(pattern, replacement, i)
            interests[idx] = clean_interest.strip()

    clean_interests = []

    for idx, i in enumerate(interests):
        if 'Race, Class, and Gender' in i:
            clean_interests.append(cleanTargetInterests(i, "Race, Class, and Gender", ','))

        elif 'Media on Race, Gender, &\nViolence' in i:
            clean_interests.append(cleanTargetInterests(i, 'Media on Race, Gender, &\nViolence', ','))

        elif 'Race, Class, and Gender' in i:
            clean_interests.append(cleanTargetInterests(i, "Race, Class, and Gender", ','))

        elif 'Violence, Crime, and Deviance' in i:
            clean_interests.append(cleanTargetInterests(i, 'Violence, Crime, and Deviance', ','))

        elif 'Crime, Law and Deviance' in i:
            clean_interests.append(cleanTargetInterests(i, 'Crime, Law and Deviance', ','))

        elif 'Policy, and Institutional Practice' in i:
            clean_interests.append(cleanTargetInterests(i, 'Policy, and Institutional Practice', ','))

        elif 'Peace, War, World Conflict, and Conflict Resolution' in i:
            clean_interests.append(cleanTargetInterests(i, 'Peace, War, World Conflict, and Conflict Resolution', ','))

        elif 'Peace, War, and Social Conflict' in i:
            clean_interests.append(cleanTargetInterests(i, 'Peace, War, and Social Conflict', ','))

        elif 'Altruism, Morality, and Social Solidarity' in i:
            clean_interests.append(cleanTargetInterests(i, 'Altruism, Morality, and Social Solidarity', ','))

        elif 'Self-help, Experts, and Advice' in i:
            clean_interests.append(cleanTargetInterests(i, 'Self-help, Experts, and Advice', ','))

        elif 'Organizations, Formal and Complex' in i:
            clean_interests.append(cleanTargetInterests(i, 'Organizations, Formal and Complex', ','))

        elif 'Sociology of Climate Change Impacts, Causes, and Policy' in i:
            clean_interests.append(cleanTargetInterests(i, 'Sociology of Climate Change Impacts, Causes, and Policy', ','))

        else:
            temp_name = cleanNewlineMeta(i)

            clean_interests.append([x.strip() for x in temp_name.split(",")])
            
    return clean_interests

def interestCounter(wordLst):
    wordCounts = {}
    for word in wordLst:
        if word in wordCounts:
            wordCounts[word] += 1
        else:
            wordCounts[word] = 1
    #convert to DataFrame
    countsForFrame = {'word' : [], 'count' : []}
    for w, c in wordCounts.items():
        countsForFrame['word'].append(w)
        countsForFrame['count'].append(c)
    return pd.DataFrame(countsForFrame)

#standardizing dept names
def standardizeDept(list_unstandard_names):
    '''
    For standardizing dept_names
    '''

    import silenus as s

    missing = []
    #loads very long dictionary from text file
    with open('data/dept_standard_dict.txt','r') as inf:
        dept_standard_dict = eval(inf.read())

    for idx, i in enumerate(list_unstandard_names):
        #creating temporary name without newlnie metacharacters
        temp_name = s.cleanNewlineMeta(i)
        temp_name = i.strip()
        if temp_name not in dept_standard_dict.keys():
            if temp_name not in dept_standard_dict.values():
                missing.append(i.strip())
        #if clean department name in standard department name dictionary
        if re.sub(r'\b\d+\b', '', temp_name).strip() in dept_standard_dict.keys():
            #standardize name to canonical version
            list_unstandard_names[idx] = dept_standard_dict.get(re.sub(r'\b\d+\b', '', temp_name).strip())

    with open('missing_unstandard_department_names.txt', 'a') as f:
        for item in set(missing):
            f.write("%s\n" % item)

    print(set(missing))

    return list_unstandard_names

def flatten_list(_2d_list):
    flat_list = []
    # Iterate through the outer list
    for element in _2d_list:
        if type(element) is list:
            # If the element is of type list, iterate through the sublist
            for item in element:
                flat_list.append(item)
        else:
            flat_list.append(element)
    return flat_list


def LoadStandardDict(path, year):
    # Loading standardized interests code and creating dictionary for mappings
    standard_interests = pd.read_excel(path, sheet_name = str(year))

    # Convert to lists with single elements
    standard_interests.standard_section = [[x] for x in standard_interests.standard_section]
    standard_interests.second_section = [[x] for x in standard_interests.second_section]

    # Combine the columns to get lists of standard codes by unstandard interests
    standard_interests.standard_section = standard_interests['standard_section'] + standard_interests['second_section']

    standard_interests = standard_interests.drop(columns=["second_section", "disagreement"])

    for idx, i in enumerate(standard_interests.standard_section.to_list()):
        for jdx, j in enumerate(i):
            if type(j) != str:
                i = i.pop(jdx)
                standard_interests.standard_section.to_list()[idx] = i

    standard_interests['unstandard_interest'] = standard_interests['unstandard_interest'].str.strip()
    standard_interests['standard_section'] = standard_interests['standard_section']

    interests_dict = dict(zip(standard_interests.unstandard_interest, standard_interests.standard_section))

    return(interests_dict)
