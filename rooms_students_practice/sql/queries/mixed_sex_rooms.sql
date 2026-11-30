-- Returns the rooms where both male and female students live.

SELECT
    r.id,
    r.name
FROM dbo.rooms AS r
INNER JOIN dbo.students AS s ON s.room = r.id
GROUP BY r.id, r.name
HAVING COUNT(DISTINCT s.sex) > 1
ORDER BY r.id;
