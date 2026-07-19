select
    row_number() over (order by subsidiary_code) as subsidiary_key,
    subsidiary_code, subsidiary_name, sector_cluster
from {{ ref('seed_subsidiary_reference') }}