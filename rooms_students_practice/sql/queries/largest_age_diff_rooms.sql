-- Returns the five rooms with the largest difference in student age.
-- The difference is calculated between the oldest and the youngest student
-- in each room.

SELECT TOP 5
    r.id,
    r.name,
    ROUND(
        CAST(
            MAX(DATEDIFF(DAY, s.birthday, GETDATE())) -
            MIN(DATEDIFF(DAY, s.birthday, GETDATE()))
        AS FLOAT) / 365.25,
        2
    ) AS age_diff
FROM dbo.rooms AS r
INNER JOIN dbo.students AS s ON s.room = r.id
GROUP BY r.id, r.name
ORDER BY age_diff DESC;
