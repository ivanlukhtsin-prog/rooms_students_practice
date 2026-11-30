-- Returns the five rooms with the smallest average age of students.
-- Age is calculated in the database as the number of years between the
-- student's birthday and the current date.

SELECT TOP 5
    r.id,
    r.name,
    ROUND(
        AVG(CAST(DATEDIFF(DAY, s.birthday, GETDATE()) AS FLOAT) / 365.25),
        2
    ) AS avg_age
FROM dbo.rooms AS r
INNER JOIN dbo.students AS s ON s.room = r.id
GROUP BY r.id, r.name
ORDER BY avg_age ASC;
