import random
from datetime import datetime, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

PH_REGIONS = [
    "NCR",                    # National Capital Region
    "CAR",                    # Cordillera Administrative Region
    "Region I",               # Ilocos Region
    "Region II",              # Cagayan Valley
    "Region III",             # Central Luzon
    "Region IV-A",            # CALABARZON
    "Region IV-B",            # MIMAROPA
    "Region V",               # Bicol Region
    "Region VI",              # Western Visayas
    "Region VII",             # Central Visayas
    "Region VIII",            # Eastern Visayas
    "Region IX",              # Zamboanga Peninsula
    "Region X",               # Northern Mindanao
    "Region XI",              # Davao Region
    "Region XII",             # SOCCSKSARGEN
    "Region XIII",            # Caraga
    "BARMM",                  # Bangsamoro Autonomous Region in Muslim Mindanao
]
PH_CITIES = [
    # NCR
    "Manila", "Quezon City", "Caloocan", "Las Piñas", "Makati",
    "Malabon", "Mandaluyong", "Marikina", "Muntinlupa", "Navotas",
    "Parañaque", "Pasay", "Pasig", "San Juan", "Taguig", "Valenzuela",

    # CAR
    "Baguio", "Tabuk",

    # Region I - Ilocos
    "Alaminos", "Batac", "Candon", "Dagupan", "Laoag",
    "San Carlos", "San Fernando", "Urdaneta", "Vigan",

    # Region II - Cagayan Valley
    "Cauayan", "Ilagan", "Santiago", "Tuguegarao",

    # Region III - Central Luzon
    "Angeles", "Balanga", "Cabanatuan", "Gapan", "Malolos",
    "Meycauayan", "Muñoz", "Olongapo", "Palayan",
    "San Fernando", "San Jose del Monte", "San Jose",
    "Tarlac", "Mabalacat",

    # Region IV-A - CALABARZON
    "Antipolo", "Bacoor", "Biñan", "Cabuyao", "Calamba",
    "Dasmariñas", "General Trias", "Imus", "Lipa", "Lucena",
    "San Pablo", "San Pedro", "Santa Rosa", "Santo Tomas",
    "Tagaytay", "Tanauan", "Trece Martires",

    # Region IV-B - MIMAROPA
    "Calapan", "Puerto Princesa",

    # Region V - Bicol
    "Iriga", "Legazpi", "Ligao", "Masbate", "Naga",
    "Sorsogon", "Tabaco",

    # Region VI - Western Visayas
    "Bacolod", "Bago", "Cadiz", "Escalante", "Himamaylan",
    "Iloilo", "Kabankalan", "La Carlota", "Passi",
    "Sagay", "San Carlos", "Silay", "Sipalay",
    "Talisay", "Victorias", "Roxas",

    # Region VII - Central Visayas
    "Bais", "Bayawan", "Bogo", "Carcar", "Cebu",
    "Danao", "Dumaguete", "Guihulngan", "Lapu-Lapu",
    "Mandaue", "Naga", "Tagbilaran", "Talisay", "Toledo",
    "Canlaon", "Tanjay",

    # Region VIII - Eastern Visayas
    "Baybay", "Borongan", "Calbayog", "Catbalogan",
    "Maasin", "Ormoc", "Tacloban",

    # Region IX - Zamboanga Peninsula
    "Dapitan", "Dipolog", "Isabela", "Pagadian",
    "Zamboanga",

    # Region X - Northern Mindanao
    "Cagayan de Oro", "El Salvador", "Gingoog",
    "Iligan", "Malaybalay", "Oroquieta",
    "Ozamiz", "Tangub", "Valencia",

    # Region XI - Davao
    "Davao", "Digos", "Mati", "Panabo",
    "Samal", "Tagum",

    # Region XII - SOCCSKSARGEN
    "General Santos", "Kidapawan", "Koronadal",
    "Tacurong",

    # Region XIII - Caraga
    "Bayugan", "Bislig", "Butuan",
    "Cabadbaran", "Surigao", "Tandag",

    # BARMM
    "Cotabato", "Lamitan", "Marawi"
]
CURRENCY = "PHP"


def ensure_dir(rel_dir: str) -> Path:
    out_dir = DATA_DIR / rel_dir
    out_dir.mkdir(parents=True, exist_ok=True)
    return out_dir


def random_id(prefix: str, n: int = 8) -> str:
    return f"{prefix}-{random.randint(10**(n-1), 10**n - 1)}"


def random_date(start_days_ago: int = 365, end_days_ago: int = 0) -> datetime:
    start = datetime.now() - timedelta(days=start_days_ago)
    end = datetime.now() - timedelta(days=end_days_ago)
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))


def iso(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%dT%H:%M:%S")


def iso_date(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d")


def write_csv(df, path):
    """Single place all generators write through — easy to swap compression/format later."""
    df.to_csv(path, index=False)
    print(f"[OK] {path} ({len(df)} rows)")
