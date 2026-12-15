-- ============================================================================
-- LFR Diplomacy & Trade Defines (Faction Opinion + Anti-Cross-Faction Trade)
-- ============================================================================

-- Allow trade opinion modifiers down to -1000 so opposing factions have < 0 trade factor (0 trade possible)
NDefines.NDiplomacy.MIN_TRUST_VALUE = -1000

-- Prevent democracies (e.g. ROM in Axis, Allies) from losing faction opinion due to world tension
NDefines.NDiplomacy.OPINION_FOR_DEMO_FROM_WT_GENERATION = 0.0

-- Lock embargoes so players cannot manually create or revoke cross-faction embargoes
NDefines.NDiplomacy.EMBARGO_COST = 6000
NDefines.NDiplomacy.REVOKE_EMBARGO_COST = 6000
NDefines.NDiplomacy.EMBARGO_THREAT_THRESHOLD = 0

-- Disable naval blockade completely (defense-in-depth alongside scripted triggers)
NDefines.NDiplomacy.NAVAL_BLOCKADE_BASE_COST = 9999
NDefines.NDiplomacy.NAVAL_BLOCKADE_THREAT_THRESHOLD = 100
NDefines.NAI.DIPLOMATIC_ACTION_NAVAL_BLOCKADE_BASE_SCORE = -9999
