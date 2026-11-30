-- Index strategy for the analytical queries.
--
-- Every query joins students to rooms on students.room and aggregates rows per
-- room, so room is the leading column of each index. This allows SQL Server to
-- seek or range-scan only the students of the current room while evaluating the
-- aggregate.
--
-- (room, birthday) supports the age calculations (MIN, MAX and AVG of birthday
-- per room). The clustering key (id) is stored in the leaf level of the index,
-- so the aggregate is covered without extra key lookups.
--
-- (room, sex) covers COUNT(DISTINCT sex) per room used by the mixed-sex query.
--
-- Single-column indexes on birthday and sex are intentionally not created.
-- A birthday index does not order rows by room, and sex has only two distinct
-- values (low selectivity), so the optimizer would not use them for GROUP BY
-- rooms.id and would fall back to a clustered index scan. A separate room index
-- is redundant because room is the leading column of both composite indexes.

CREATE INDEX IX_students_room_birthday ON dbo.students (room, birthday);
CREATE INDEX IX_students_room_sex ON dbo.students (room, sex);
