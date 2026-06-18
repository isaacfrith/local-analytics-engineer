with source as (
    -- The ref() function is dbt's magic. It automatically figures out the correct 
    -- database schema and table name for our 'raw_customers' seed file.
    select * from {{ ref('raw_customers') }}
),

transformed as (
    select
        id as customer_id,
        first_name || ' ' || last_name as full_name,
        email
    from source
)

select * from transformed
