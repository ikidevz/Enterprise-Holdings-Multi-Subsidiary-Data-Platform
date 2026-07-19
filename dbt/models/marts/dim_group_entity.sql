select subsidiary_code, subsidiary_name, sector_cluster, parent_group
from {{ ref('seed_subsidiary_reference') }}