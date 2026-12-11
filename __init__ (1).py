"""Lectura y escritura segura de EDIT.BIN de Winning Eleven 2010 (PS3)."""
from .editbin import (EditBin, Player, EditBinError, UnsupportedVariantError, Validation,
                      SaveReport, compute_crc, diff_ranges, field_at,
                      HEADER_SIZE, RECORD_SIZE, STAT_FIELDS)
from .teams import Team, read_teams, find_team_table, TEAM_RECORD_SIZE
__all__ = ["Team", "read_teams", "find_team_table", "TEAM_RECORD_SIZE", "EditBin", "Player", "EditBinError", "UnsupportedVariantError", "Validation",
           "SaveReport", "compute_crc", "diff_ranges", "field_at",
           "HEADER_SIZE", "RECORD_SIZE", "STAT_FIELDS"]
