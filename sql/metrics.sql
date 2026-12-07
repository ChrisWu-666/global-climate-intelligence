DROP VIEW IF EXISTS age_gap;
DROP VIEW IF EXISTS energy_support;
DROP VIEW IF EXISTS survey_detail;
CREATE VIEW survey_detail AS
SELECT f.*, c.country,q.question_short,q.category,a.age,e.education,r.response
FROM fact_survey f JOIN dim_country c USING(country_id)
JOIN dim_question q USING(question_id) JOIN dim_age a USING(age_id)
JOIN dim_education e USING(education_id) JOIN dim_response r USING(question_id,response_id);
CREATE VIEW energy_support AS
SELECT country,age,education,grain,
CASE WHEN COUNT(pct)=2 AND COUNT(*)=2 THEN SUM(pct) END AS rapid_support_pct,
MAX(CASE WHEN response='Very quickly' THEN pct END) AS strong_support_pct
FROM survey_detail WHERE question_id=10 AND response IN ('Very quickly','Somewhat quickly')
GROUP BY country,age,education,grain;
CREATE VIEW age_gap AS
WITH paired AS (SELECT country,
MAX(CASE WHEN age='18 to 35' THEN rapid_support_pct END) AS young_pct,
MAX(CASE WHEN age='60 plus' THEN rapid_support_pct END) AS older_pct
FROM energy_support WHERE grain='age' AND country!='Global' GROUP BY country),
gaps AS (SELECT *,young_pct-older_pct AS gap_pp FROM paired WHERE young_pct IS NOT NULL AND older_pct IS NOT NULL)
SELECT *,ABS(gap_pp) AS absolute_gap_pp,DENSE_RANK() OVER(ORDER BY ABS(gap_pp) DESC) AS gap_rank FROM gaps;
