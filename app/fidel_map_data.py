# Comprehensive mapping for Amharic and Tigrinya Fidel (Ge'ez) script 
# to Roman (Latin) script for use in rule-based transliteration fallback.
# This map includes all 7 orders for the 33 basic consonant families and 
# follows conventional transliteration rules suitable for Amharic and Tigrinya.

_FIDEL_MAP = {
    # H A W T E L L (ሀ ለ ሐ መ ሠ ረ ሰ ሸ) --------------------------------
    # 1st Order (-e/ä)
    'ሀ': 'he', 'ለ': 'le', 'ሐ': 'hhe', 'መ': 'me', 'ሠ': 'se', 'ረ': 're', 'ሰ': 'se', 'ሸ': 'she',
    # 2nd Order (-u)
    'ሁ': 'hu', 'ሉ': 'lu', 'ሑ': 'hhu', 'ሙ': 'mu', 'ሡ': 'su', 'ሩ': 'ru', 'ሱ': 'su', 'ሹ': 'shu',
    # 3rd Order (-i)
    'ሂ': 'hi', 'ሊ': 'li', 'ሒ': 'hhi', 'ሚ': 'mi', 'ሢ': 'si', 'ሪ': 'ri', 'ሲ': 'si', 'ሺ': 'shi',
    # 4th Order (-a)
    'ሃ': 'ha', 'ላ': 'la', 'ሓ': 'hha', 'ማ': 'ma', 'ሣ': 'sa', 'ራ': 'ra', 'ሳ': 'sa', 'ሻ': 'sha',
    # 5th Order (-ie/e)
    'ሄ': 'he', 'ሌ': 'le', 'ሔ': 'hhe', 'ሜ': 'me', 'ሤ': 'se', 'ሬ': 're', 'ሴ': 'se', 'ሼ': 'she',
    # 6th Order (vowel-less)
    'ህ': 'h', 'ል': 'l', 'ሕ': 'hh', 'ም': 'm', 'ሥ': 's', 'ር': 'r', 'ስ': 's', 'ሽ': 'sh',
    # 7th Order (-o)
    'ሆ': 'ho', 'ሎ': 'lo', 'ሖ': 'hho', 'ሞ': 'mo', 'ሦ': 'so', 'ሮ': 'ro', 'ሶ': 'so', 'ሾ': 'sho',

    # Q B T CH HH N NY A K KH (ቀ በ ተ ቸ ኀ ነ ኘ አ ከ ኸ) ----------------------
    # 1st Order (-e/ä)
    'ቀ': 'qe', 'በ': 'be', 'ተ': 'te', 'ቸ': 'che', 'ኀ': 'hhe', 'ነ': 'ne', 'ኘ': 'nye', 'አ': 'e', 'ከ': 'ke', 'ኸ': 'khe',
    # 2nd Order (-u)
    'ቁ': 'qu', 'ቡ': 'bu', 'ቱ': 'tu', 'ቹ': 'chu', 'ኁ': 'hhu', 'ኑ': 'nu', 'ኙ': 'nyu', 'ኡ': 'u', 'ኩ': 'ku', 'ኹ': 'khu',
    # 3rd Order (-i)
    'ቂ': 'qi', 'ቢ': 'bi', 'ቲ': 'ti', 'ቺ': 'chi', 'ኂ': 'hhi', 'ኒ': 'ni', 'ኚ': 'nyi', 'ኢ': 'i', 'ኪ': 'ki', 'ኺ': 'khi',
    # 4th Order (-a)
    'ቃ': 'qa', 'ባ': 'ba', 'ታ': 'ta', 'ቻ': 'cha', 'ኃ': 'hha', 'ና': 'na', 'ኛ': 'nya', 'ኣ': 'a', 'ካ': 'ka', 'ኻ': 'kha',
    # 5th Order (-ie/e)
    'ቄ': 'qe', 'ቤ': 'be', 'ቴ': 'te', 'ቼ': 'che', 'ኄ': 'hhe', 'ኔ': 'ne', 'ኜ': 'nye', 'ኤ': 'e', 'ኬ': 'ke', 'ኼ': 'khe',
    # 6th Order (vowel-less)
    'ቅ': 'q', 'ብ': 'b', 'ት': 't', 'ች': 'ch', 'ኅ': 'hh', 'ን': 'n', 'ኝ': 'ny', 'እ': '', 'ክ': 'k', 'ኽ': 'kh',
    # 7th Order (-o)
    'ቆ': 'qo', 'ቦ': 'bo', 'ቶ': 'to', 'ቾ': 'cho', 'ኆ': 'hho', 'ኖ': 'no', 'ኞ': 'nyo', 'ኦ': 'o', 'ኮ': 'ko', 'ኾ': 'kho',
    
    # W A Z ZH Y D J G (ወ ዐ ዘ ዠ የ ደ ጀ ገ) ----------------------------
    # 1st Order (-e/ä)
    'ወ': 'we', 'ዐ': 'a', 'ዘ': 'ze', 'ዠ': 'zhe', 'የ': 'ye', 'ደ': 'de', 'ጀ': 'je', 'ገ': 'ge',
    # 2nd Order (-u)
    'ዉ': 'wu', 'ዑ': 'u', 'ዙ': 'zu', 'ዡ': 'zhu', 'ዩ': 'yu', 'ዱ': 'du', 'ጁ': 'ju', 'ጉ': 'gu',
    # 3rd Order (-i)
    'ዊ': 'wi', 'ዒ': 'i', 'ዚ': 'zi', 'ዢ': 'zhi', 'ዪ': 'yi', 'ዲ': 'di', 'ጂ': 'ji', 'ጊ': 'gi',
    # 4th Order (-a)
    'ዋ': 'wa', 'ዓ': 'a', 'ዛ': 'za', 'ዣ': 'zha', 'ያ': 'ya', 'ዳ': 'da', 'ጃ': 'ja', 'ጋ': 'ga',
    # 5th Order (-ie/e)
    'ዌ': 'we', 'ዔ': 'e', 'ዜ': 'ze', 'ዤ': 'zhe', 'ዬ': 'ye', 'ዴ': 'de', 'ጄ': 'je', 'ጌ': 'ge',
    # 6th Order (vowel-less)
    'ው': 'w', 'ዕ': '', 'ዝ': 'z', 'ዥ': 'zh', 'ይ': 'y', 'ድ': 'd', 'ጅ': 'j', 'ግ': 'g',
    # 7th Order (-o)
    'ዎ': 'wo', 'ዖ': 'o', 'ዞ': 'zo', 'ዦ': 'zho', 'ዮ': 'yo', 'ዶ': 'do', 'ጆ': 'jo', 'ጎ': 'go',
    
    # TT CHCH PP TS TS F P (ጠ ጨ ጰ ጸ ፀ ፈ ፐ) ----------------------------
    # 1st Order (-e/ä)
    'ጠ': 'tte', 'ጨ': 'chche', 'ጰ': 'ppe', 'ጸ': 'tse', 'ፀ': 'tse', 'ፈ': 'fe', 'ፐ': 'pe',
    # 2nd Order (-u)
    'ጡ': 'ttu', 'ጩ': 'chchu', 'ጱ': 'ppu', 'ጹ': 'tsu', 'ፁ': 'tsu', 'ፉ': 'fu', 'ፑ': 'pu',
    # 3rd Order (-i)
    'ጢ': 'tti', 'ጪ': 'chchi', 'ጲ': 'ppi', 'ጺ': 'tsi', 'ፂ': 'tsi', 'ፊ': 'fi', 'ፒ': 'pi',
    # 4th Order (-a)
    'ጣ': 'tta', 'ጫ': 'chcha', 'ጳ': 'ppa', 'ጻ': 'tsa', 'ፃ': 'tsa', 'ፋ': 'fa', 'ፓ': 'pa',
    # 5th Order (-ie/e)
    'ጤ': 'tte', 'ጬ': 'chche', 'ጴ': 'ppe', 'ጼ': 'tse', 'ፄ': 'tse', 'ፌ': 'fe', 'ፔ': 'pe',
    # 6th Order (vowel-less)
    'ጥ': 'tt', 'ጭ': 'chch', 'ጵ': 'pp', 'ጽ': 'ts', 'ፅ': 'ts', 'ፍ': 'f', 'ፕ': 'p',
    # 7th Order (-o)
    'ጦ': 'tto', 'ጮ': 'chcho', 'ጶ': 'ppo', 'ጾ': 'tso', 'ፆ': 'tso', 'ፎ': 'fo', 'ፖ': 'po',

    # Labialized Variants (e.g., kwa)
    'ቋ': 'qwa', 'ኳ': 'kwa', 'ኋ': 'hwa', 'ጓ': 'gwa', 'ሏ': 'lwa',
    'ቊ': 'qwi', 'ኵ': 'kwi', 'ኊ': 'hwi', 'ጒ': 'gwi', 
    'ቍ': 'qw', 'ኵ': 'kw', 'ኍ': 'hw', 'ጕ': 'gw', 
    
    # Punctuation and Spacing
    '።': '. ', '፡': ' ', '፣': ', ', '፤': '; ', '፥': ': ', ' ': ' '
}
# Specific map for common Ge'ez compound name prefixes (e.g., in Tigrinya/Amharic)
# These are handled separately in the local fallback logic before the main character map.
_COMPOUND_PREFIX_MAP = {
    'ገ/': 'Gebre',  
    'ተ/': 'Tekle',  
    'ወ/': 'Welde',  
    'ለ/': 'Lete',   
    'ሃ/': 'Haile',  
    'ሀ/': 'Haile',  
    'ኪ/': 'Kidane', 
}