-- ==============================================================================================================================================
-- Text Adjustments - Fix text keys for changes made elsewhere
-- ==============================================================================================================================================

-- ===================================================================================================================================
-- Policy Fixes
-- ===================================================================================================================================

UPDATE [Language_en_US] SET Text = '[COLOR_POSITIVE_TEXT]Mercenary Army[ENDCOLOR][NEWLINE]Allows the purchase of Landsknecht units. Upon researching Globalization, you can also purchase Private Military Contractors.' WHERE Tag = 'TXT_KEY_POLICY_TRADE_UNIONS_HELP';

