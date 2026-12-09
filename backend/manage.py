"""Maintainer data controls; never exposed as a public endpoint."""
import argparse
from services import database


def purge_research():
    with database.connection() as execute:
        execute('DELETE FROM analyses')
        execute('DELETE FROM snapshots')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action', choices=['purge-research'])
    parser.add_argument('--confirm', action='store_true', help='Permanently delete saved analyses and market snapshots')
    args = parser.parse_args()
    if not args.confirm:
        parser.error('Use --confirm only when you intend to permanently delete saved research and snapshots.')
    purge_research()
    print('Saved research and market snapshots deleted. Watchlist retained. Manage host backups separately.')
