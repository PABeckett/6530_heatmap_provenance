#queries to access different tables at different rates
#mostly as proof-of-concept, since hw01 queries took hours on non-indexed sqlite

QUERIES = [

    ("WQ1", 40, """
        SELECT
            COUNT(*) AS num_action_movies_2010s
        FROM titles t
        WHERE t.type = 'movie'
          AND t.premiered BETWEEN 2010 AND 2019
          AND ',' || t.genres || ',' LIKE '%,Action,%';
    """),

    ("WQ2", 40, """
        SELECT
            COUNT(*) AS num_people_70s_80s
        FROM people p
        WHERE p.born BETWEEN 1970 AND 1989;
    """),

    ("WQ3", 35, """
        SELECT
            COUNT(*) AS num_director_rows
        FROM crew c
        WHERE c.category = 'director';
    """),

    ("WQ4", 30, """
        SELECT
            COUNT(*) AS num_highly_rated_popular
        FROM ratings r
        WHERE r.rating >= 8.0
          AND r.votes  >= 100000;
    """),

    ("WQ5", 25, """
        SELECT
            COUNT(*) AS num_season_one_episodes
        FROM episodes e
        WHERE e.season_number = 1;
    """),

    ("WQ6", 25, """
        SELECT
            COUNT(*) AS num_us_akas
        FROM akas a
        WHERE a.region = 'US';
    """),

    ("WQ7", 8, """
        SELECT
            COUNT(*) AS num_90s_popular_movies
        FROM titles  t
        JOIN ratings r
              ON r.title_id = t.title_id
        WHERE t.type = 'movie'
          AND t.premiered BETWEEN 1990 AND 1999
          AND r.votes >= 50000;
    """),

    ("WQ8", 5, """
        SELECT
            p.person_id,
            p.name,
            COUNT(*) AS num_titles
        FROM people p
        JOIN crew   c ON c.person_id = p.person_id
        JOIN titles t ON t.title_id  = c.title_id
        WHERE t.type = 'movie'
          AND t.premiered BETWEEN 2000 AND 2010
          AND c.category IN ('actor', 'actress')
        GROUP BY p.person_id, p.name
        HAVING COUNT(*) >= 20;
    """),

    ("WQ9", 2, """
    /* WQ9: 1955-born people, 9th decile by average movie rating */
    WITH actor_movie_1955 AS (
        SELECT
            p.person_id,
            p.name,
            t.title_id
        FROM people p
        JOIN crew   c ON c.person_id = p.person_id
        JOIN titles t ON t.title_id  = c.title_id
        WHERE p.born = 1955
          AND t.type = 'movie'
    ),
    actor_ratings AS (
        SELECT
            name,
            ROUND(AVG(r.rating), 2) AS rating
        FROM actor_movie_1955 am
        JOIN ratings r ON r.title_id = am.title_id
        GROUP BY am.person_id, name
    ),
    deciles AS (
        SELECT
            name,
            rating,
            NTILE(10) OVER (ORDER BY rating) AS rating_decile
        FROM actor_ratings
    )
    SELECT name, rating
    FROM deciles
    WHERE rating_decile = 9
    ORDER BY rating DESC, name ASC;
    """),

]
