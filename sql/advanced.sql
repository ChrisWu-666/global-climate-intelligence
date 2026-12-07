DROP VIEW IF EXISTS kpi_detail;
CREATE VIEW kpi_detail AS
WITH expected AS (SELECT metric,COUNT(*) AS n FROM metric_definition GROUP BY metric)
SELECT s.country,s.age,s.education,s.grain,m.metric,
CASE WHEN COUNT(s.pct)=MAX(e.n) AND COUNT(*)=MAX(e.n) THEN SUM(s.pct) END AS value_pct
FROM survey_detail s JOIN metric_definition m USING(question_id,response) JOIN expected e USING(metric)
GROUP BY s.country,s.age,s.education,s.grain,m.metric;
