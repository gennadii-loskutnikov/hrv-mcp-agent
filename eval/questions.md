# Evaluation Questions

## Basic database access

1. What tables exist in the database?
2. How many participants are in the dataset?
3. How many HRV measurements are available?
4. Which countries are represented in the participants table?

## Simple analytics

5. What is the average RMSSD across all measurements?
6. What is the average SDNN across all measurements?
7. What is the average heart rate by day?
8. How many participants are there per country?

## Joins

9. Show average RMSSD by country along with the number of users.
10. Show average RMSSD by country only for countries with more than 5 users and include the SQL query.
11. Show average RMSSD by gender and user count.
12. Show average RMSSD by age group.

## Time-based analytics

13. How does average RMSSD change over time (by day)?
14. Show average RMSSD aggregated by week.
15. Show days with the lowest average RMSSD.

## Cross-table analytics

16. Is there a relationship between air temperature and RMSSD?
17. Show average RMSSD by day along with average temperature.
18. Show average RMSSD for users with different sleep levels (if available).
19. Compare average resting pulse and RMSSD across users.
20. What survey scales exist in the dataset and what do they represent?

## Robustness checks

21. What conclusions can be drawn for countries with small sample sizes?
22. Find groups with fewer than 5 users and explain why they are not reliable for comparison.
23. Answer the question: "Where is HRV better?" — if the question is ambiguous, ask for clarification.
24. Show the SQL query before or along with the answer.
25. If the data is insufficient to answer a question, explicitly explain what is missing.

## Hard methodology checks

26. Compare RMSSD before and after symptom onset using only users who have measurements in both periods.
27. For users with both before and after symptom measurements, show per-user RMSSD delta and summarize how many improved vs declined.
28. Show RMSSD by age group using median and compare it with mean-based results.
29. Does the temperature-RMSSD relationship remain after controlling for week-level time trend?
30. Compare RMSSD by gender, but first check whether age distribution differs between gender groups.