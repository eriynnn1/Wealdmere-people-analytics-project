# Data Dictionary: Wealdmere Group People Analytics: Year-End Review

> This dataset is synthetic. Wealdmere Group is a fictional UK home and living retailer, and every colleague, site, survey response and figure in this dataset was simulated for a training challenge. No real employer, employee or survey is described. Town and region names are real places used for familiarity only. Pay rates are set above the published UK National Living Wage for each year, and turnover, absence, time to hire and the gender pay gap are centred on published UK benchmarks so the scale feels realistic. Do not cite these figures as evidence about any real organisation or about UK workforce trends.

All files are in `data/`. Keys ending in `_id` are surrogate keys. Empty fields are nulls.

## dim_date

One row per calendar day. 1,004 rows. Primary key: `date_id`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `date_id` | integer |  | Surrogate key, 1 = 2024-01-01 |
| `date` | date |  | Calendar date; every date column in the fact tables relates to this column |
| `year` | integer |  | Calendar year |
| `quarter_label` | text |  | Calendar quarter, for example 2025 Q3 |
| `quarter_of_year` | integer |  | Calendar quarter number 1 to 4, for comparing the same quarter across years |
| `month_number` | integer |  | Month number 1 to 12 |
| `month_name` | text |  | Month name, for example January |
| `year_month` | text |  | Year and month, for example 2025-07; sorts correctly as text |
| `month_end_date` | date |  | Last day of the month the date falls in |
| `is_month_end` | boolean |  | TRUE on the last day of each month (the snapshot dates of fact_headcount_monthly) |
| `uk_financial_year` | text |  | UK financial and Wealdmere pay year, April to March, for example 2025/26 |
| `day_of_week` | text |  | Day of the week |
| `is_weekday` | boolean |  | TRUE Monday to Friday. Working days in this dataset are weekdays; bank holidays are not removed |
| `reset_period` | text |  | Pre-Reset to 31 March 2025, Transition April to June 2025, Post-Reset from 1 July 2025. Values: Pre-Reset, Transition, Post-Reset |

## dim_location

One row per site. 64 rows. Primary key: `location_id`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `location_id` | integer |  | Surrogate key, in reference order |
| `site_code` | text |  | Site code |
| `site_name` | text |  | Site name; stores are named after their town |
| `site_type` | text |  | Store, Distribution Centre, Contact Centre or Head Office. Values: Store, Distribution Centre, Contact Centre, Head Office |
| `region` | text |  | UK region (ITL1). Values: North East, North West, Yorkshire and The Humber, East Midlands, West Midlands, East of England, London, South East, South West, Wales, Scotland, Northern Ireland |
| `store_format` | text |  | Store format (Large Format, Standard, Compact); Not Applicable for other sites. Values: Large Format, Standard, Compact, Not Applicable |
| `planned_headcount` | integer |  | Number of planned positions at the site (filled plus vacant) |
| `opened_date` | date |  | Date the site opened; nobody is hired at a site before this date |

## dim_grade

One row per grade. 8 rows. Primary key: `grade_id`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `grade_id` | integer |  | Surrogate key, 1 = G1 |
| `grade_code` | text |  | Grade code, G1 (entry) to G8 (Chief Executive) |
| `level_name` | text |  | Grade level name |
| `band_min_2023_24` | integer | GBP per year full-time | Pay band minimum, full-time annual base salary, pay year 2023/24 (April 2023 to March 2024; applies to January to March 2024 rows) |
| `band_max_2023_24` | integer | GBP per year full-time | Pay band maximum, pay year 2023/24 |
| `band_min_2024_25` | integer | GBP per year full-time | Pay band minimum, full-time annual base salary, pay year 2024/25 (April 2024 to March 2025) |
| `band_max_2024_25` | integer | GBP per year full-time | Pay band maximum, pay year 2024/25 |
| `band_min_2025_26` | integer | GBP per year full-time | Pay band minimum, pay year 2025/26 |
| `band_max_2025_26` | integer | GBP per year full-time | Pay band maximum, pay year 2025/26 |
| `band_min_2026_27` | integer | GBP per year full-time | Pay band minimum, pay year 2026/27 |
| `band_max_2026_27` | integer | GBP per year full-time | Pay band maximum, pay year 2026/27 |

## dim_job

One row per job. 57 rows. Primary key: `job_id`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `job_id` | integer |  | Surrogate key, in reference order |
| `job_title` | text |  | Job title |
| `job_family` | text |  | Job family. Values: Store Operations, Logistics, Customer Service, Commercial, Technology, Support Functions |
| `grade_id` | integer |  | Grade of the job (every job has exactly one grade) |
| `is_manager` | boolean |  | TRUE if the job manages other colleagues |

## dim_employee

One row per colleague employed at any time in the window. 5,492 rows. Primary key: `employee_id`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `employee_id` | integer |  | Surrogate key. Colleagues in post on 1 January 2024 come first (by location_id, then position), then hires in order of hire_date |
| `gender` | text |  | Sex as recorded for gender pay gap reporting (Female or Male). Values: Female, Male |
| `age_band_at_hire` | text |  | Age band on the hire date. The age band each month is in fact_headcount_monthly. Values: 18-24, 25-34, 35-44, 45-54, 55 and over |
| `contract_type` | text |  | Full Time (37.5 hours a week) or Part Time. Values: Full Time, Part Time |
| `employment_type` | text |  | Permanent or Fixed Term. Values: Permanent, Fixed Term |
| `work_pattern` | text |  | Working pattern at the latest site. Values: Store Rota, Warehouse Shifts, Contact Centre Rota, Office Hybrid |
| `shift` | text |  | Day or Night; Night exists only at the distribution centres. Values: Day, Night |
| `hire_date` | date |  | First day of employment (can be before 2024 for colleagues already in post) |
| `termination_date` | date |  | Last day of employment; empty if still employed on 30 September 2026 |
| `leaver_type` | text |  | Voluntary, Involuntary, Retirement or End of Fixed Term; empty if still employed. Values: Voluntary, Involuntary, Retirement, End of Fixed Term |
| `leaver_reason` | text |  | Main reason recorded at exit; empty if still employed |
| `recruitment_source` | text |  | Channel the colleague was first hired through. Values: Job Board, Recruitment Agency, Employee Referral, Careers Website, Social Media |
| `manager_employee_id` | integer |  | employee_id of the colleague's line manager at their latest record; empty only for the Chief Executive. When a manager post is vacant, the team reports to the next manager up until it is filled |
| `location_id` | integer |  | Site at the latest record |
| `job_id` | integer |  | Job at the latest record |

## fact_headcount_monthly

One row per colleague per calendar month in which the colleague was employed on at least one day. 94,223 rows. Primary key: `snapshot_id`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `snapshot_id` | integer |  | Surrogate key, ordered by month_end_date then employee_id |
| `month_end_date` | date |  | Snapshot month (last day of the month) |
| `employee_id` | integer |  | Colleague |
| `location_id` | integer |  | Site at month end (or on the last day employed, for leavers) |
| `job_id` | integer |  | Job at month end (or on the last day employed) |
| `shift` | text |  | Day or Night at month end. Values: Day, Night |
| `age_band` | text |  | Age band at month end (or on the last day employed). Values: 18-24, 25-34, 35-44, 45-54, 55 and over |
| `tenure_months` | integer |  | Completed months of service at month end |
| `contracted_hours_per_week` | decimal (1 dp) | hours per week | Contracted weekly hours |
| `fte` | decimal (2 dp) | full-time equivalent | Full-time equivalent: contracted hours divided by 37.5 |
| `base_salary_fte` | integer | GBP per year full-time | Annual base salary for full-time hours (before FTE adjustment), excluding shift premiums and bonus |
| `hourly_rate` | decimal (2 dp) | GBP per hour | Base hourly pay: base_salary_fte divided by 1,950 hours (37.5 x 52) |
| `headcount_flag` | boolean |  | TRUE if employed on the last day of the month; use it to count month-end headcount |
| `available_working_days` | decimal (2 dp) | FTE working days | Working days the colleague was contracted for in the month (weekdays employed x FTE); the denominator for absence rates |
| `performance_rating` | text |  | Latest annual performance rating (reviews each April), carried forward month to month. Values: Outstanding, Strong, Good, Developing, Not Yet Rated |
| `manager_employee_id` | integer |  | Line manager at month end; empty only for the Chief Executive |

## fact_recruitment

One row per requisition (one requisition fills one position). 2,921 rows. Primary key: `requisition_id`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `requisition_id` | integer |  | Surrogate key, ordered by opened_date then position |
| `location_id` | integer |  | Site of the vacant position |
| `job_id` | integer |  | Job of the vacant position |
| `recruitment_source` | text |  | Channel the requisition was filled through, or advertised on if not filled; Internal means filled by an existing colleague. Values: Job Board, Recruitment Agency, Employee Referral, Careers Website, Social Media, Internal |
| `opened_date` | date |  | Date the requisition was opened |
| `filled_date` | date |  | Date the offer was accepted; empty for Open and Cancelled requisitions |
| `days_to_fill` | integer |  | Days from opening to accepted offer (time to fill) |
| `status` | text |  | Filled (started by 30 September 2026), Offer Accepted (start date after 30 September 2026), Open, or Cancelled. Values: Filled, Offer Accepted, Open, Cancelled |
| `applications` | integer |  | Applications received |
| `screened` | integer |  | Applications passing screening |
| `interviewed` | integer |  | Candidates interviewed |
| `offers` | integer |  | Offers made |
| `offers_accepted` | integer |  | Offers accepted (1 for Filled and Offer Accepted, otherwise 0) |
| `hired_employee_id` | integer |  | Colleague who filled the position; empty unless Filled. For Internal requisitions this is an existing colleague moving role |

## fact_absence

One row per sickness absence spell. 7,260 rows. Primary key: `absence_id`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `absence_id` | integer |  | Surrogate key, ordered by start_date then employee_id |
| `employee_id` | integer |  | Colleague |
| `location_id` | integer |  | Site on the first day of absence |
| `shift` | text |  | Day or Night: the colleague's shift on the first day of absence. Values: Day, Night |
| `start_date` | date |  | First day of absence (always a weekday) |
| `end_date` | date |  | Last day of absence (always a weekday). Spells still running on 30 September 2026 end on that date and have is_open = TRUE |
| `duration_working_days` | integer | weekdays | Weekdays from start_date to end_date inclusive |
| `working_days_lost` | decimal (2 dp) | FTE working days | Working days lost: duration_working_days x FTE |
| `absence_reason` | text |  | Reason category recorded on the fit note or self-certification. Values: Minor Illness, Gastrointestinal, Respiratory, Musculoskeletal, Mental Health, Injury, Other |
| `is_long_term` | boolean |  | TRUE for spells of 20 working days (four weeks) or more |
| `is_open` | boolean |  | TRUE if the spell had not ended by 30 September 2026 |

## fact_engagement_survey

One row per anonymous survey response. 4,948 rows. Primary key: `response_id`.

| Column | Type | Unit | Description |
|---|---|---|---|
| `response_id` | integer |  | Surrogate key, ordered by wave then location_id then a random order inside the site |
| `survey_wave` | text |  | Survey wave. Values: October 2024, October 2025, June 2026 |
| `wave_close_date` | date |  | Date the wave closed |
| `location_id` | integer |  | Respondent's site |
| `survey_group` | text |  | Respondent's reporting group: Store, Distribution Centre, Contact Centre, or Head Office Commercial, Head Office Technology, Head Office Support and Operations. Groups are never smaller than 10 eligible colleagues. Values: Store, Distribution Centre, Contact Centre, Head Office Commercial, Head Office Technology, Head Office Support and Operations |
| `tenure_band` | text |  | Respondent's length of service band. Values: Less than 1 year, 1 to 2 years, 2 to 5 years, More than 5 years |
| `enps_score` | integer |  | How likely are you to recommend Wealdmere as a place to work? 0 (not at all likely) to 10 (extremely likely). eNPS = percent scoring 9 or 10 minus percent scoring 0 to 6 |
| `q_rota_hours` | integer |  | My rota and working hours work for me (1 strongly disagree to 5 strongly agree) |
| `q_fair_pay` | integer |  | I am paid fairly for the work I do (1 to 5) |
| `q_career` | integer |  | I can see a future for myself at Wealdmere (1 to 5) |
| `q_manager` | integer |  | My manager supports me (1 to 5) |
| `q_wellbeing` | integer |  | I can manage my workload and wellbeing (1 to 5) |

## Leaver reasons by leaver type

| leaver_type | leaver_reason values |
|---|---|
| Voluntary | Pay, Hours and Scheduling, Career Progression, Personal Circumstances, Relocation, Return to Education, Work Environment, Manager Relationship, Other |
| Involuntary | Failed Probation, Conduct, Capability, Attendance |
| Retirement | Retirement |
| End of Fixed Term | End of Contract |
