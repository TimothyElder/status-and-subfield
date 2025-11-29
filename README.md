## Status and Subfield

The `scan2text` file takes images and converts them to plain text files. The `text2data` takes the plain text files and outputs csvs for analysis.

The important thing about the regular expression that carves up the plaintext file by departments is that departments need to be delimited by the phrase "Affiliated and Joint Appointments, Part-Time, and Emeritus Faculty". Which is to say that phrase appears and then the regex will stop match and start searching for the next instance. 

If you need to get a handle on the regex and how it works (besides reaching out to me with more questions), I'd recommend dropping the regex and the plaintext file into this tester: https://regex101.com/. It really is invaluable for regular expressions.

Further, and this change will require simple changes in the regex, I'd recommend doing `string.lower()` to the plaintext files before running `text2data` but for your purposes that might be necessary. Its an obvious thing that I should have done when I first started working on this but I was young and dumb and didn't know any better.

There is a sample plaintext file in the `data` directory.