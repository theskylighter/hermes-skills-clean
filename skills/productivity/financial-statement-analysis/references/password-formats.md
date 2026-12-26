# Indian Bank Statement Password Formats

Common password patterns used by Indian banks for password-protected e-statement PDFs.

## ICICI Bank
**Pattern:** First 4 letters of cardholder name (lowercase) + DDMM of DOB
**Example:** Name `USER_NAME`, DOB `DD Month YYYY` → password `XXXXDDMM`
**Rule:** Enter name as mentioned on the card, all lowercase, no spaces, no salutation, no special characters.

## SBI Card
**Pattern:** Typically DOB in DDMMYYYY format
**Note:** SBI rotates password formats. When the statement email says "there has been a change in the password configuration," the new format is usually explained in an attached image. The agent cannot read images reliably — ask the user for the password or DOB rather than guessing.

## General unlock procedure
1. Try `pdftotext` without a password first (some statements are not actually encrypted).
2. If encrypted, try DOB patterns: DDMMYYYY, DDMMYY, MMYYYY, YYYY.
3. Try name-based patterns (ICICI: first 4 letters + DDMM).
4. Try card last-4 digits.
5. If all fail, ask the user for the password.

## Where to find DOB
- Check cron logs for previously used `--dob` values using `search_files`
- Check environment config files for stored DOB
- Check the monthly analysis cron wrapper

## Install pikepdf
Install `pikepdf` on the system Python interpreter used by cron wrappers. Encrypted ICICI/SBI statement PDFs cannot be unlocked without it.
