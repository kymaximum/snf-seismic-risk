"""Step 1. Facility inventory: CMS records for California with adjudicated coordinates."""
import _path  # noqa: F401
from snfrisk import config as C
from snfrisk.data import load_cms, load_geocodes, build_inventory


def main():
    inv = build_inventory(load_cms(C.CMS_CSV), load_geocodes(C.GEOCODE_CSV))
    C.DERIVED.mkdir(parents=True, exist_ok=True)
    inv.to_csv(C.DERIVED / "facilities.csv", index=False)
    print(f"facilities: {len(inv):,}   certified beds: {inv.beds.sum():,}")
    print(f"freestanding: {(~inv.hospital_based).sum():,}   hospital-based: {inv.hospital_based.sum():,}")
    print("coordinate source:", inv.coord_source.value_counts().to_dict())


if __name__ == "__main__":
    main()
