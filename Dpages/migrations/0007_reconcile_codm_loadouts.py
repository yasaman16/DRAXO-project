from django.db import migrations


# In-game attachment names and slot order from accessible GamoGift CODM pages.
REFERENCE_LOADOUTS = [
    ["iso-hemlock-mp-ref-1","ISO Hemlock","تفنگ تهاجمی","mp",1,[["دهانه","Huscher-65 Silencer"],["لوله","LR-30/56"],["لیزر","Corio LAZ-44 V3"],["دسته جلو","FSS Sharkfin 90"],["دسته عقب","Phantom Grip"]]],
    ["iso-hemlock-mp-ref-2","ISO Hemlock","تفنگ تهاجمی","mp",2,[["دهانه","Huscher-65 Silencer"],["لوله","RCQ-7"],["قنداق","ISO Stockless Mod"],["لیزر","Corio LAZ-44 V3"],["دسته جلو","FSS Sharkfin 90"]]],
    ["cronen-squall-mp-ref-1","Cronen Squall","تفنگ تهاجمی","mp",1,[["دهانه","Huscher-65 Silencer"],["لوله","S86.6 16\""],["قنداق","B13 Pad"],["پرک سلاح","Sleight of Hand"],["لیزر","SZ 1MW PEQ"]]],
    ["cronen-squall-mp-ref-2","Cronen Squall","تفنگ تهاجمی","mp",2,[["دهانه","Huscher-65 Silencer"],["لوله","LR6.8 22\""],["لیزر","SZ 1MW PEQ"],["خشاب","50 Round Drums"],["دسته عقب","Phantom Grip"]]],
    ["bal-27-mp-ref-1","BAL-27","تفنگ تهاجمی","mp",1,[["لوله","Prowl-IV Barrel"],["قنداق","Clarent Light Stock"],["لیزر","SL Razorhawk Laser Light"],["دسته جلو","FSS Sharkfin 90"],["دسته عقب","Channel-M Grip"]]],
    ["bal-27-br-ref-1","BAL-27","تفنگ تهاجمی","br",1,[["دهانه","VT-7 Spiritfire Suppressor"],["قنداق","Sandbar Heavy Stock"],["لیزر","SL Razorhawk Laser Light"],["دسته جلو","Paracord Grip"],["دسته عقب","Channel-M Grip"]]],
    ["lachmann-556-mp-ref-1","Lachmann-556","تفنگ تهاجمی","mp",1,[["دهانه","Polafire-S"],["لوله","Lachmann Nova Barrel"],["قنداق","FT Mobile Stock"],["دسته جلو","FTAC Ripper"],["دسته عقب","S-Grip Zero"]]],
    ["lachmann-556-mp-ref-2","Lachmann-556","تفنگ تهاجمی","mp",2,[["دهانه","Polarfire-S"],["لوله","Lachmann Nova Barrel"],["قنداق","LM-S Factory G79 Stock"],["لیزر","Corio LAZ-44 V3"],["دسته جلو","Cornerstone Bipod"]]],
    ["ram-7-mp-ref-1","RAM-7","تفنگ تهاجمی","mp",1,[["دهانه","Tactical Suppressor"],["لوله","FSS Ranger"],["قنداق","XRK Melee Stock"],["دسته جلو","Tactical Foregrip"],["دسته عقب","Granulated Grip Tape"]]],
    ["ram-7-mp-ref-2","RAM-7","تفنگ تهاجمی","mp",2,[["دهانه","MiP Light Flash Guard"],["لوله","FSS Ranger"],["قنداق","XRK Melee Stock"],["خشاب","50 Round Reload"],["دسته عقب","Granulated Grip Tape"]]],
    ["vargo-s-mp-ref-1","Vargo-S","تفنگ تهاجمی","mp",1,[["دهانه","Maxim Silencer"],["لوله","NAZARYAN 336 MM AG"],["قنداق","GABRIELYAN LP 33"],["دسته جلو","M1941 Handstop"],["دسته عقب","Polymer Grip"]]],
    ["xm4-mp-ref-1","XM4","تفنگ تهاجمی","mp",1,[["دهانه","Agency Suppressor"],["لوله","13.5\" Task Force"],["خشاب","35 Round Speed Mag"],["دسته عقب","Serpent Wrap"]]],
    ["xm4-mp-ref-2","XM4","تفنگ تهاجمی","mp",2,[["لوله","13.5\" Reinforced Heavy"],["قنداق","SAS Combat Stock"],["دسته جلو","Bruiser Grip"],["خشاب","STANAG 50 Rnd"],["دسته عقب","Dropshot Wrap"]]],
    ["lag-53-mp-ref-1","LAG 53","تفنگ تهاجمی","mp",1,[["دهانه","OWC Light Suppressor"],["دوربین","Classic Red Dot Sight"],["قنداق","Factory 18\" Aluminum Stock"],["لیزر","Aim Assist Laser"],["دسته عقب","Granulated Grip Tape"]]],
    ["bp50-mp-ref-1","BP50","تفنگ تهاجمی","mp",1,[["دهانه","Maxim Silencer"],["لوله","LEROY 438mm Rapid"],["قنداق","Removed Stock"],["خشاب","7.62x54MMR 30 Round Mags"],["دسته عقب","Stippled Grip"]]],
    ["bp50-mp-ref-2","BP50","تفنگ تهاجمی","mp",2,[["دهانه","Recoil Booster"],["لوله","LEROY 438mm Rapid"],["قنداق","LEROY Custom"],["خشاب","30 Russian Short 60 Round Drums"],["دسته عقب","Stippled Grip"]]],
    ["type-19-mp-ref-1","Type 19","تفنگ تهاجمی","mp",1,[["دهانه","North-Industry Heavyweight Suppressor"],["لوله","Accurate/Supportive Long Barrel"],["قنداق","Steady Stock"],["دسته جلو","Laser Integrated Foregrip"],["دسته عقب","Polymer Grip"]]],
    ["type-19-mp-ref-2","Type 19","تفنگ تهاجمی","mp",2,[["دهانه","North-Industry Heavyweight Suppressor"],["لوله","Accurate/Supportive Long Barrel"],["قنداق","Agile Stock"],["خشاب","Fast Reload Mag"],["دسته عقب","Polymer Grip"]]],
    ["groza-mp-ref-1","Groza","تفنگ تهاجمی","mp",1,[["دهانه","Agency Suppressor"],["لوله","16.2\" GRU Composite"],["قنداق","KGB Pad"],["خشاب","40 Rnd Drum"],["دسته عقب","Firm Grip Tape"]]],
    ["grau-5-56-mp-ref-1","Grau 5.56","تفنگ تهاجمی","mp",1,[["دهانه","Tactical Suppressor"],["لوله","Tempus 26.4\" Archangel"],["قنداق","No Stock"],["خشاب","60 Round Mag"],["دسته عقب","Cronen Sniper Elite"]]],
    ["grau-5-56-mp-ref-2","Grau 5.56","تفنگ تهاجمی","mp",2,[["دهانه","Monolithic Suppressor"],["لوله","Tempus 26.4″ Archangel"],["دسته جلو","Strike Foregrip"],["خشاب","50 Round Mags"],["دسته عقب","Cronen Sniper Elite"]]],
    ["em2-mp-ref-1","EM2","تفنگ تهاجمی","mp",1,[["دهانه","Agency Suppressor"],["لوله","27.4\" Ranger"],["لیزر","Aim Assist Laser"],["دسته جلو","Field Agent Foregrip"],["دسته عقب","Firm Grip Tape"]]],
    ["krig-6-mp-ref-1","Krig 6","تفنگ تهاجمی","mp",1,[["دهانه","Agency Suppressor"],["لوله","5.3\" Extend Barrel"],["لیزر","Aim Assist Laser"],["دسته جلو","Field Agent Foregrip"],["دسته عقب","Firm Grip Tape"]]],
    ["krig-6-mp-ref-2","Krig 6","تفنگ تهاجمی","mp",2,[["لوله","QWC Marksman"],["دوربین","Classic Red Dot Sight"],["دسته جلو","BO Foregrip"],["خشاب","Large Extended Mag B"],["دسته عقب","Rustle Grip Tape"]]],
    ["krig-6-br-ref-1","Krig 6","تفنگ تهاجمی","br",1,[["لوله","QWC Marksman"],["دوربین","Tactical Scope"],["لیزر","Aim Assist Laser"],["دسته جلو","Field Agent Foregrip"],["خشاب","Large Extended Mag B"]]],
    ["oden-mp-ref-1","Oden","تفنگ تهاجمی","mp",1,[["دهانه","Monolithic Suppressor"],["لوله","OWC Ranger"],["پرک سلاح","FMJ"],["خشاب","Extended Mag A"],["دسته عقب","Granulated Grip Tape"]]],
    ["oden-mp-ref-2","Oden","تفنگ تهاجمی","mp",2,[["لوله","MIP Light Barrel (Short)"],["دوربین","Classic Holographic Sight"],["قنداق","YKM Light Stock"],["پرک سلاح","Sleight of Hand"],["دسته عقب","Stippled Grip Tape"]]],
    ["oden-br-ref-1","Oden","تفنگ تهاجمی","br",1,[["دهانه","OWC Light Suppressor"],["لوله","OWC Marksman"],["دوربین","3x Tactical Scope 1"],["قنداق","RTC Steady Stock"],["دسته عقب","Stippled Grip Tape"]]],
    ["kilo-141-mp-ref-1","Kilo 141","تفنگ تهاجمی","mp",1,[["دهانه","Tactical Suppressor"],["لوله","MIP Extended Light Barrel"],["دسته جلو","Ranger Foregrip"],["خشاب","Large Extended Mag B"],["دسته عقب","Granulated Grip Tape"]]],
    ["kilo-141-mp-ref-2","Kilo 141","تفنگ تهاجمی","mp",2,[["دهانه","Tactical Suppressor"],["قنداق","RTC Steady Stock"],["پرک سلاح","Sleight of Hand"],["لیزر","QWC Laser - Tactical"],["خشاب","Large Extended Mag A"]]],
    ["kilo-141-br-ref-1","Kilo 141","تفنگ تهاجمی","br",1,[["لوله","QWC Marksman"],["قنداق","RTC Steady Stock"],["لیزر","QWC Laser - Tactical"],["خشاب","Large Extended Mag B"],["دسته عقب","Granulated Grip Tape"]]],
    ["swordfish-mp-ref-1","Swordfish","تفنگ تهاجمی","mp",1,[["لوله","MIP Light"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Strike Foregrip"],["خشاب","Halberd Mag"],["دسته عقب","Stippled Grip Tape"]]],
    ["swordfish-mp-ref-2","Swordfish","تفنگ تهاجمی","mp",2,[["لوله","MP Light"],["قنداق","OWC Skeleton Stock"],["لیزر","OWC Laser – Tactical"],["دسته جلو","Tactical Foregrip A"],["دسته عقب","Stippled Grip Tape"]]],
    ["m13-mp-ref-1","M13","تفنگ تهاجمی","mp",1,[["لوله","RTC Mini Barrel"],["قنداق","No Stock"],["دسته جلو","Tactical Foregrip A"],["خشاب","300 RTC Double Stock 40 Round"],["دسته عقب","Granulated Grip Tape"]]],
    ["m13-mp-ref-2","M13","تفنگ تهاجمی","mp",2,[["لوله","RTC Silencer Barrel"],["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","300 RTC Double Stack 40 Round"],["دسته عقب","Granulated Grip Tape"]]],
    ["m13-br-ref-1","M13","تفنگ تهاجمی","br",1,[["دهانه","RTC Light Muzzle Brake"],["دوربین","3X Tactical Scope 1"],["لیزر","QWC Laser - Tactical"],["دسته جلو","Merc Foregrip"],["خشاب","300 RTC Double Stack 40 Round"]]],
    ["cr-56-amax-mp-ref-1","CR-56 AMAX","تفنگ تهاجمی","mp",1,[["دهانه","Monolithic Suppressor"],["لوله","MIP Custom Long"],["قنداق","No Stock"],["لیزر","OWC Laser – Tactical"],["خشاب","Extended Mag A"]]],
    ["hvk-30-mp-ref-1","HVK-30","تفنگ تهاجمی","mp",1,[["دهانه","Tactical Suppressor"],["لوله","OWC Marksman"],["پرک سلاح","Sleight of Hand"],["خشاب","Large Caliber Ammo"],["دسته عقب","Rubberized Grip Tape"]]],
    ["dr-h-mp-ref-1","DR-H","تفنگ تهاجمی","mp",1,[["دهانه","OWC Light Compensator"],["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","25 Round OTM Mag"],["دسته عقب","Stippled Grip Tape"]]],
    ["dr-h-mp-ref-2","DR-H","تفنگ تهاجمی","mp",2,[["دهانه","Monolithic Suppressor"],["قنداق","MIP Strike Stock"],["دسته جلو","Operator Foregrip"],["خشاب","25 Round OTM Mag"],["دسته عقب","Stippled Grip Tape"]]],
    ["dr-h-br-ref-1","DR-H","تفنگ تهاجمی","br",1,[["دهانه","Monolithic Suppressor"],["لوله","OWC Ranger"],["دسته جلو","Strike Foregrip"],["خشاب","25 Round OTM Mag"],["دسته عقب","Stippled Grip Tape"]]],
    ["kn-44-mp-ref-1","KN-44","تفنگ تهاجمی","mp",1,[["دهانه","RTC Light Muzzle Brake"],["لوله","MIP Light Barrel (Short)"],["قنداق","No Stock"],["دسته جلو","Operator Foregrip"],["دسته عقب","Stippled Grip Tape"]]],
    ["kn-44-mp-ref-2","KN-44","تفنگ تهاجمی","mp",2,[["دهانه","Tactical Suppressor"],["لوله","MIP Light Barrel (Short)"],["قنداق","YKM Combat Stock"],["دسته جلو","Tactical Foregrip A"],["دسته عقب","Granulated Grip Tape"]]],
    ["kn-44-br-ref-1","KN-44","تفنگ تهاجمی","br",1,[["دهانه","OWC Light Compensator"],["لوله","OWC Marksman"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Strike Foregrip"],["دسته عقب","Granulated Grip Tape"]]],
    ["man-o-war-mp-ref-1","Man-O-War","تفنگ تهاجمی","mp",1,[["لوله","MIP Light Barrel (Short)"],["قنداق","MIP Strike Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Strike Foregrip"],["دسته عقب","Granulated Grip Tape"]]],
    ["man-o-war-mp-ref-2","Man-O-War","تفنگ تهاجمی","mp",2,[["دهانه","RTC Huge Suppressor"],["لوله","MIP Light Barrel (Short)"],["قنداق","YKM Combat Stock"],["لیزر","OWC Laser - Tactical"],["دسته عقب","Granulated Grip Tape"]]],
    ["man-o-war-br-ref-1","Man-O-War","تفنگ تهاجمی","br",1,[["لوله","OWC Ranger"],["قنداق","MIP Strike Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Strike Foregrip"],["خشاب","30 Round Extended Mag"]]],
    ["lk24-mp-ref-1","LK24","تفنگ تهاجمی","mp",1,[["قنداق","No Stock"],["پرک سلاح","FMJ"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Strike Foregrip"],["دسته عقب","Granulated Grip Tape"]]],
    ["lk24-mp-ref-2","LK24","تفنگ تهاجمی","mp",2,[["لوله","YKM Integral Suppressor Light"],["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Strike Foregrip"],["دسته عقب","Granulated Grip Tape"]]],
    ["lk24-br-ref-1","LK24","تفنگ تهاجمی","br",1,[["لوله","OWC Marksman"],["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","40 Round Extended Mag"],["دسته عقب","Granulated Grip Tape"]]],
    ["asm10-mp-ref-1","ASM10","تفنگ تهاجمی","mp",1,[["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Tactical Foregrip A"],["خشاب","40 Round Extended Mag"],["دسته عقب","Granulated Grip Tape"]]],
    ["asm10-mp-ref-2","ASM10","تفنگ تهاجمی","mp",2,[["دهانه","RTC Light Muzzle Brake"],["لوله","MIP Light Barrel (Short)"],["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["دسته عقب","Granulated Grip Tape"]]],
    ["asm10-br-ref-1","ASM10","تفنگ تهاجمی","br",1,[["دهانه","Monolithic Suppressor"],["قنداق","MIP Strike Stock"],["دسته جلو","Strike Foregrip"],["خشاب","40 Round Extended Mag"],["دسته عقب","Stippled Grip Tape"]]],
    ["m4-mp-ref-1","M4","تفنگ تهاجمی","mp",1,[["لوله","MIP Light"],["قنداق","No Stock"],["دسته جلو","Merc Foregrip"],["خشاب","40 Round Extended Mag"],["دسته عقب","Rubberized Grip Tape"]]],
    ["m4-mp-ref-2","M4","تفنگ تهاجمی","mp",2,[["لوله","YKM Integral Suppressor Light"],["قنداق","MIP Strike Stock"],["دسته جلو","Ranger Foregrip"],["خشاب","40 Round Extended Mag"],["دسته عقب","Stippled Grip Tape"]]],
    ["m4-br-ref-1","M4","تفنگ تهاجمی","br",1,[["لوله","OWC Marksman"],["قنداق","YKM Combat Stock"],["دسته جلو","Ranger Foregrip"],["خشاب","50 Round Extended Mag"],["دسته عقب","Rubberized Grip Tape"]]],
    ["ak117-mp-ref-1","AK117","تفنگ تهاجمی","mp",1,[["دهانه","RTC Light Muzzle Brake"],["قنداق","OWC Skeleton Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","40 Round Extended Mag"],["دسته عقب","Stippled Grip Tape"]]],
    ["ak117-mp-ref-2","AK117","تفنگ تهاجمی","mp",2,[["دهانه","Tactical Suppressor"],["قنداق","OWC Skeleton Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Strike Foregrip"],["دسته عقب","Stippled Grip Tape"]]],
    ["ak117-br-ref-1","AK117","تفنگ تهاجمی","br",1,[["دهانه","OWC Light Compensator"],["لوله","OWC Marksman"],["قنداق","No Stock"],["دسته جلو","Strike Foregrip"],["خشاب","40 Round Extended Mag"]]],
    ["ak-47-mp-ref-1","AK-47","تفنگ تهاجمی","mp",1,[["دهانه","OWC Light Compensator"],["لوله","MIP Light Barrel (Short)"],["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Strike Foregrip"]]],
    ["ak-47-mp-ref-2","AK-47","تفنگ تهاجمی","mp",2,[["دهانه","Monolithic Suppressor"],["لوله","OWC Ranger"],["قنداق","No Stock"],["دسته جلو","Strike Foregrip"],["دسته عقب","Granulated Grip Tape"]]],
    ["ak-47-br-ref-1","AK-47","تفنگ تهاجمی","br",1,[["دهانه","OWC Light Compensator"],["لوله","MIP Extended Light Barrel"],["قنداق","MIP Strike Stock"],["دسته جلو","Strike Foregrip"],["دسته عقب","Stippled Grip Tape"]]],
    ["static-hv-mp-ref-1","Static-HV","مسلسل دستی","mp",1,[["لوله","Auger 840 Light Barrel"],["قنداق","No Stock"],["پرک سلاح","Akimbo"],["دسته جلو","OP-X9"],["دسته عقب","Warcat 90 Grip"]]],
    ["static-hv-mp-ref-2","Static-HV","مسلسل دستی","mp",2,[["لوله","Supe-SIL Suppressed Barrel"],["قنداق","SL Tac Hive V.4 Stock"],["لیزر","Kimura RYL33 Laser Sight"],["دسته جلو","Paracord Grip"],["دسته عقب","Thar-V1.2 Grip"]]],
    ["fss-hurricane-mp-ref-1","FSS Hurricane","مسلسل دستی","mp",1,[["لوله","FSS-X7 Barrel"],["قنداق","Torrent Span-9"],["لیزر","SZ 1MW PEQ"],["دسته جلو","FSS Sharkfin 90"],["دسته عقب","XTEN Grip"]]],
    ["fss-hurricane-mp-ref-2","FSS Hurricane","مسلسل دستی","mp",2,[["دهانه","Silentfire XG6"],["لوله","FTac Coldforge 16\" Barrel"],["قنداق","Torrent Span-9"],["لیزر","SZ 1MW PEQ"],["دسته جلو","Edge-47 Grip"]]],
    ["lc10-mp-ref-1","LC10","مسلسل دستی","mp",1,[["دهانه","Suppressor"],["لوله","13.9\" Task Force"],["قنداق","Bandit Steady Stock"],["خشاب","45 Round Mags"],["دسته عقب","Dropshot Wrap"]]],
    ["lc10-mp-ref-2","LC10","مسلسل دستی","mp",2,[["دهانه","Suppressor"],["لوله","14.5\" Ranger"],["قنداق","SAS Combat Stock"],["خشاب","Fast Reload"],["دسته عقب","Dropshot Wrap"]]],
    ["sten-mp-ref-1","Sten","مسلسل دستی","mp",1,[["دهانه","Recoil Booster"],["لوله","SA 65mm Rapid"],["دسته جلو","M1903 Strife Angled"],["خشاب","7.62 Gorenko 32 Round Mags"],["دسته عقب","Granular Grip"]]],
    ["sten-mp-ref-2","Sten","مسلسل دستی","mp",2,[["دهانه","Quicksilver Silencer"],["لوله","SA 65mm Rapid"],["دسته جلو","SMLE Pistol Grip"],["خشاب","45 ACE 20 Round Fast Mags"],["دسته عقب","Leather Grip"]]],
    ["uss-9-mp-ref-1","USS 9","مسلسل دستی","mp",1,[["دهانه","Monolithic Suppressor"],["لوله","13.1\" First Responder"],["قنداق","Standard-Issue Wood Stock"],["خشاب","41 AE 32-Round Mags"],["دسته عقب","Granulated Grip Tape"]]],
    ["uss-9-mp-ref-2","USS 9","مسلسل دستی","mp",2,[["دهانه","Tactical Suppressor"],["لوله","13.1\" First Responder"],["قنداق","No Stock"],["دسته جلو","Strike Foregrip"],["خشاب","41 AE 32-Round Mags"]]],
    ["ots-9-mp-ref-1","OTs 9","مسلسل دستی","mp",1,[["دهانه","Agency Suppressor"],["قنداق","Agile Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Field Agent Foregrip"],["خشاب","Large Extended Mag B"]]],
    ["lapa-mp-ref-1","LAPA","مسلسل دستی","mp",1,[["دهانه","Agency Suppressor"],["لوله","10.2\" Ranger"],["دوربین","Red Dot Sight 3"],["لیزر","Aim Assist Laser"],["دسته جلو","BO Foregrip"]]],
    ["switchblade-x9-mp-ref-1","Switchblade X9","مسلسل دستی","mp",1,[["دهانه","Tactical Suppressor"],["لوله","MIP Extended Light Barrel"],["قنداق","YKM Light Stock"],["خشاب","Extended Mag A"],["دسته عقب","Granulated Grip Tape"]]],
    ["ppsh-41-mp-ref-1","PPSh-41","مسلسل دستی","mp",1,[["دهانه","Monolithic Suppressor"],["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Focused Foregrip"]]],
    ["ppsh-41-mp-ref-2","PPSh-41","مسلسل دستی","mp",2,[["دهانه","RTC Light Muzzle Brake"],["لیزر","MIP Laser 5mW"],["دسته جلو","Focused Foregrip"],["خشاب","35 Round Fast Reload"],["دسته عقب","Rustle Grip Tape"]]],
    ["ppsh-41-br-ref-1","PPSh-41","مسلسل دستی","br",1,[["دهانه","QWC Light Compensator"],["دوربین","Holographic Sight 3"],["قنداق","RTC Steady Stock"],["پرک سلاح","Sleight of Hand"],["دسته جلو","Focused Foregrip"]]],
    ["cbr4-mp-ref-1","CBR4","مسلسل دستی","mp",1,[["دهانه","Tactical Suppressor"],["لوله","OWC Marksman"],["قنداق","YKM Combat Stock"],["دسته جلو","Granulated Grip Tape"],["دسته عقب","Granulated Grip Tape"]]],
    ["qxr-mp-ref-1","QXR","مسلسل دستی","mp",1,[["دهانه","MIP Light Flash Guard"],["قنداق","No Stock"],["پرک سلاح","Enhanced Bolt"],["لیزر","OWC Laser - Tactical"],["خشاب","Fast Reload Ammunition"]]],
    ["qxr-mp-ref-2","QXR","مسلسل دستی","mp",2,[["دهانه","Monolithic Suppressor"],["لوله","OWC Marksman"],["قنداق","MIP Strike Stock"],["پرک سلاح","Enhanced Bolt"],["لیزر","OWC Laser - Tactical"]]],
    ["agr-556-mp-ref-1","AGR 556","مسلسل دستی","mp",1,[["دهانه","Tactical Suppressor"],["لوله","MIP Extended Light Barrel"],["قنداق","YKM Light Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","Extended Mag A"]]],
    ["fennec-mp-ref-1","Fennec","مسلسل دستی","mp",1,[["دهانه","Monolithic Suppressor"],["قنداق","RTC Steady Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","Extended Mag A"],["دسته عقب","Granulated Grip Tape"]]],
    ["qq9-mp-ref-1","QQ9","مسلسل دستی","mp",1,[["دهانه","OWC Light Compensator"],["قنداق","No Stock"],["دسته جلو","Merc Foregrip"],["خشاب","10mm 30 Round Reload"],["دسته عقب","Stippled Grip Tape"]]],
    ["qq9-mp-ref-2","QQ9","مسلسل دستی","mp",2,[["لوله","Monolithic Intergral Suppressor"],["قنداق","MIP Strike Stock"],["دسته جلو","Operator Foregrip"],["خشاب","10mm 30 Round Reload"],["دسته عقب","Stippled Grip Tape"]]],
    ["qq9-br-ref-1","QQ9","مسلسل دستی","br",1,[["لوله","Monolithic Integral Suppressor"],["قنداق","YKM Light Stock"],["دسته جلو","Strike Foregrip"],["خشاب","45 Round Extended Mag"],["دسته عقب","Graulated Grip Tape"]]],
    ["cordite-mp-ref-1","Cordite","مسلسل دستی","mp",1,[["لوله","Light Barrel"],["قنداق","MIP Strike Stock"],["پرک سلاح","Sleight of Hand"],["لیزر","OWC Laser – Tactical"],["دسته عقب","Stippled Grip Tape"]]],
    ["cordite-mp-ref-2","Cordite","مسلسل دستی","mp",2,[["دهانه","Monolithic Suppressor"],["لوله","OWC Marksman"],["قنداق","YKM Light Stock"],["لیزر","MIP Laser 5mW"],["دسته عقب","Stippled Grip Tape"]]],
    ["rus-79u-mp-ref-1","RUS-79U","مسلسل دستی","mp",1,[["دهانه","OWC Light Compensator"],["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Ranger Foregrip"],["دسته عقب","Granulated Grip Tape"]]],
    ["rus-79u-mp-ref-2","RUS-79U","مسلسل دستی","mp",2,[["لوله","YKM Integral Suppressor Light"],["قنداق","MIP Strike Stock"],["دسته جلو","Ranger Foregrip"],["خشاب","38 Round Fast Reload"],["دسته عقب","Stippled Grip Tape"]]],
    ["rus-79u-br-ref-1","RUS-79U","مسلسل دستی","br",1,[["لوله","YKM Integral Suppressor Light"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Strike Foregrip"],["خشاب","50 Round Extended Mag"],["دسته عقب","Stippled Grip Tape"]]],
    ["lw3-tundra-mp-ref-1","LW3-Tundra","تک‌تیرانداز","mp",1,[["دهانه","Tactical Suppressor"],["قنداق","Bandit Steady Stock"],["پرک سلاح","FMJ"],["خشاب","7 Rnd"],["دسته عقب","Serpent Wrap"]]],
    ["lw3-tundra-mp-ref-2","LW3-Tundra","تک‌تیرانداز","mp",2,[["دهانه","Wrapped Suppressor"],["لوله","28.2″ Tiger Team"],["قنداق","Bandit Steady Stock"],["خشاب","7 RND"],["دسته عقب","Airborne Elastic Wrap"]]],
    ["hdr-mp-ref-1","HDR","تک‌تیرانداز","mp",1,[["دهانه","Monolithic Suppressor"],["لوله","26.9\" HDR Pro"],["قنداق","FTAC Stalker-Scout"],["پرک سلاح","Sleight of Hand"],["لیزر","OWC Laser - Tactical"]]],
    ["hdr-mp-ref-2","HDR","تک‌تیرانداز","mp",2,[["دهانه","Heavy Suppressor"],["قنداق","FTAC Champion"],["پرک سلاح","FMJ"],["دسته جلو","Bipod"],["خشاب","9 Round Mags"]]],
    ["zrg-20mm-mp-ref-1","ZRG 20mm","تک‌تیرانداز","mp",1,[["دهانه","OWC Light Suppressor"],["لوله","MIP Light Barrel (Short)"],["قنداق","YKM Light Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","Anti-Vehicle Mag"]]],
    ["zrg-20mm-mp-ref-2","ZRG 20mm","تک‌تیرانداز","mp",2,[["دهانه","RTC Compensator"],["لوله","OWC Marksman"],["قنداق","RTC Steady Stock"],["پرک سلاح","Fast Switch"],["دسته جلو","Bipod"]]],
    ["koshka-mp-ref-1","Koshka","تک‌تیرانداز","mp",1,[["لوله","MiP Light Barrel (Short)"],["لیزر","OWC Laser - Tactical"],["خشاب","8 Round Fast Extended Mag"],["دسته عقب","Stippled Grip Tape"]]],
    ["rytec-amr-mp-ref-1","Rytec AMR","تک‌تیرانداز","mp",1,[["لوله","MIP Light Barrel (Short)"],["قنداق","OWC Skeleton Stock"],["پرک سلاح","Full Ammo"],["لیزر","OWC Laser - Tactical"],["دسته عقب","Stippled Grip Tape"]]],
    ["outlaw-mp-ref-1","Outlaw","تک‌تیرانداز","mp",1,[["لوله","MIP Memorial Cowboy"],["قنداق","YKM Combat Stock"],["پرک سلاح","FMJ"],["خشاب","12 Round Reload"],["دسته عقب","Stippled Grip Tape"]]],
    ["outlaw-mp-ref-2","Outlaw","تک‌تیرانداز","mp",2,[["لوله","MIP Tac Long"],["قنداق","RTC Steady Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","9 Round Reload"],["دسته عقب","Stippled Grip Tape"]]],
    ["locus-mp-ref-1","Locus","تک‌تیرانداز","mp",1,[["لوله","YKM Lightweight Short"],["قنداق","OWC Skeleton Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","OWC Stopping Power Reload"],["دسته عقب","Stippled Grip Tape"]]],
    ["locus-mp-ref-2","Locus","تک‌تیرانداز","mp",2,[["لوله","YKM Lightweight Short"],["قنداق","OWC Skeleton Stock"],["پرک سلاح","FMJ"],["خشاب","OWC Stopping Power Reload"],["دسته عقب","Stippled Grip Tape"]]],
    ["dl-q33-mp-ref-1","DL Q33","تک‌تیرانداز","mp",1,[["لوله","MIP Light"],["قنداق","YKM Combat Stock"],["پرک سلاح","Sleight of Hand"],["لیزر","OWC Laser - Tactical"],["خشاب","Extended Mag A"]]],
    ["dl-q33-mp-ref-2","DL Q33","تک‌تیرانداز","mp",2,[["دهانه","Tactical Suppressor"],["لوله","MIP Light"],["قنداق","YKM Combat Stock"],["پرک سلاح","FMJ"],["خشاب","Extended Mag A"]]],
    ["so-14-mp-ref-1","SO-14","مارکزمن","mp",1,[["دهانه","Echoless-80"],["لوله","18\" T300 Barrel"],["قنداق","5GN Tactical Cheek Rest"],["پرک سلاح","Wild Fire"],["خشاب","50 Round Drums"]]],
    ["so-14-mp-ref-2","SO-14","مارکزمن","mp",2,[["دهانه","Polarfire-S"],["لوله","18\" T300 Barrel"],["دوربین","HMW-20 Optic"],["قنداق","5GN Tactical Cheek Rest"],["پرک سلاح","Disable"]]],
    ["3-line-rifle-mp-ref-1","3-Line Rifle","مارکزمن","mp",1,[["دهانه","Maxim Silencer"],["لوله","EMPRESS 700MM TNO2"],["قنداق","ZAC CUSTOM MZ"],["دسته جلو","SMILE Pistol Grip"],["خشاب","30-06 20 ROUND MAGS"]]],
    ["type-63-mp-ref-1","Type 63","مارکزمن","mp",1,[["دهانه","GRU Silencer"],["لوله","16.4\" Titanium"],["قنداق","KGB Pad"],["خشاب","GRU Mag Clamp"],["دسته عقب","Field Tape"]]],
    ["mk2-mp-ref-1","MK2","مارکزمن","mp",1,[["لوله","18.0 Sport Barrel"],["قنداق","MIP Sport Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","30 - 30 Ammo"],["دسته عقب","Stippled Grip Tape"]]],
    ["sks-mp-ref-1","SKS","مارکزمن","mp",1,[["دهانه","Tactical Suppressor"],["لوله","MIP Extended Light Barrel"],["قنداق","MIP Stalker Stock"],["پرک سلاح","Disable"],["دسته عقب","Granulated Grip Tape"]]],
    ["sks-mp-ref-2","SKS","مارکزمن","mp",2,[["دهانه","OWC Light Suppressor"],["لیزر","OWC Laser Tactical"],["دسته جلو","Strike Foregrip"],["خشاب","Extended Mag A"]]],
    ["kilo-bolt-action-mp-ref-1","Kilo Bolt-Action","مارکزمن","mp",1,[["دهانه","OWC Light Suppressor"],["لوله","MIP Extended Light Barrel"],["دوربین","3x Tactical Scope 3"],["لیزر","OWC Laser - Tactical"],["خشاب","OWC Stopping Power Reload"]]],
    ["dp27-mp-ref-1","DP27","مسلسل سبک","mp",1,[["دهانه","Maxim Silencer"],["لوله","EMPRESS 490MM Rapid"],["قنداق","ZAC S2M"],["خشاب","6.5MM SAKURA 63 Round Pans"],["دسته عقب","Granular Grip"]]],
    ["dp27-mp-ref-2","DP27","مسلسل سبک","mp",2,[["دهانه","Quicksilver Silencer"],["لوله","KDVALEVSKAYA 604 MM"],["قنداق","EMPRESS VZV"],["خشاب","7.62x54MMR 50 Round Fast Bolts"],["دسته عقب","Taped Grip"]]],
    ["mg42-mp-ref-1","MG42","مسلسل سبک","mp",1,[["دهانه","Scythe Compensator"],["قنداق","Krausnick S91mg"],["دسته جلو","MK6 PARA"],["خشاب","8MM Jaeger 100 Round Fast Mags"],["دسته عقب","Leather Grip"]]],
    ["mg42-mp-ref-2","MG42","مسلسل سبک","mp",2,[["دهانه","Maxim Silencer"],["قنداق","Krausnick S91 Padded"],["دسته جلو","Carver Foregrip"],["خشاب","8MM Jaeger 100 Round Fast Mags"],["دسته عقب","Granular Grip"]]],
    ["pkm-mp-ref-1","PKM","مسلسل سبک","mp",1,[["لوله","MIP Light"],["قنداق","YKM Light Stock"],["لیزر","OWC Laser - Tactical"],["دسته جلو","Snatch Foregrip"],["دسته عقب","Granulated Grip Tape"]]],
    ["hades-mp-ref-1","Hades","مسلسل سبک","mp",1,[["لوله","Rapid Fire Barrel"],["قنداق","Agile Stock"],["لیزر","Aim Assist Laser"],["دسته جلو","Crossbar"],["خشاب","84 Round Hybrid Mag"]]],
    ["holger-26-mp-ref-1","Holger 26","مسلسل سبک","mp",1,[["دوربین","Classic red dot sight"],["قنداق","YKM Combat Stock"],["لیزر","OWC Laser tactical"],["دسته جلو","Strike Foregrip"],["دسته عقب","Granulated Grip Tape"]]],
    ["holger-26-mp-ref-2","Holger 26","مسلسل سبک","mp",2,[["لوله","MIP Light Barrel (Short)"],["قنداق","No Stock"],["لیزر","OWC Laser – Tactical"],["خشاب","Holger-26K Double-Stack Carbine Mag"],["دسته عقب","Granulated Grip Tape"]]],
    ["holger-26-br-ref-1","Holger 26","مسلسل سبک","br",1,[["لوله","MIP Light Barrel (Short)"],["قنداق","No Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","Holger-26K Double-Stack Carbine Mag"],["دسته عقب","Granulated Grip Tape"]]],
    ["chopper-mp-ref-1","Chopper","مسلسل سبک","mp",1,[["دهانه","Monolithic Suppressor"],["لوله","Chopper Infantry"],["پرک سلاح","FMJ"],["لیزر","OWC Laser – Tactical"],["دسته جلو","Heavy Handle"]]],
    ["chopper-mp-ref-2","Chopper","مسلسل سبک","mp",2,[["دهانه","Monolithic Suppressor"],["لوله","Chopper Special Forces"],["پرک سلاح","FMJ"],["لیزر","OWC Laser -Tactical"],["دسته جلو","Heavy Handle"]]],
    ["rpd-mp-ref-1","RPD","مسلسل سبک","mp",1,[["دهانه","OWC Light Compensator"],["لوله","OWC Compact Barrel"],["قنداق","No Stock"],["لیزر","OWC Laser – Tactical"],["دسته عقب","Stippled Grip Tape"]]],
    ["rpd-mp-ref-2","RPD","مسلسل سبک","mp",2,[["دهانه","OWC Light Compensator"],["لوله","Cooling Compressor Barrel"],["قنداق","RTC Steady Stock"],["لیزر","OWC Laser – Tactical"],["دسته جلو","Snatch Foregrip"]]],
    ["m4lmg-mp-ref-1","M4LMG","مسلسل سبک","mp",1,[["لوله","MIP Stock Barrel"],["لیزر","OWC Laser-Tactical"],["دسته جلو","Tactical Foregrip A"],["خشاب","30 Round Light Reload"],["دسته عقب","Granulated Grip Tape"]]],
    ["mx-guardian-mp-ref-1","MX Guardian","شاتگان","mp",1,[["دهانه","SA MX-50"],["لوله","MX-G Mobile"],["قنداق","Rustler Pad"],["لیزر","RTC Laser 1mW"],["دسته جلو","HEX-40 Grip"]]],
    ["mx-guardian-mp-ref-2","MX Guardian","شاتگان","mp",2,[["دهانه","SA MX-50"],["لوله","MX-G Mobile"],["لیزر","RTC Laser 1mW"],["خشاب","MX Pro Mag"],["دسته عقب","Stream-SK"]]],
    ["jak-12-mp-ref-1","JAK-12","شاتگان","mp",1,[["دهانه","Marauder Suppressor"],["لوله","MiP Extended Light Barrel"],["قنداق","MiP Stalker Stock"],["لیزر","OWC Laser - Tactical"],["خشاب","Extended Mag C"]]],
    ["krm-262-mp-ref-1","KRM-262","شاتگان","mp",1,[["دهانه","Marauder Suppressor"],["لوله","Extended Barrel (+2)"],["قنداق","No Stock"],["لیزر","MIP Laser 5MW"],["دسته عقب","Granulated Grip Tape"]]],
    ["krm-262-mp-ref-2","KRM-262","شاتگان","mp",2,[["دهانه","Marauder Suppressor"],["لوله","Extended Barrel (+2)"],["قنداق","RTC Steady Stock"],["لیزر","MIP Laser 5mW"],["دسته عقب","Firm Grip Tape"]]],
    ["krm-262-br-ref-1","KRM-262","شاتگان","br",1,[["دهانه","Marauder Suppressor"],["لوله","RTC Light Extended"],["قنداق","RTC Strike Stock"],["لیزر","RTC Laser 1mw"],["دسته عقب","Granulated Grip Tape"]]],
    ["by15-mp-ref-1","BY15","شاتگان","mp",1,[["دهانه","Marauder Suppressor"],["لوله","RTC Extended Light Barrel"],["قنداق","No Stock"],["لیزر","MIP Laser 5mW"],["دسته عقب","Stippled Grip Tape"]]],
    ["by15-mp-ref-2","BY15","شاتگان","mp",2,[["دهانه","Marauder Suppressor"],["دوربین","Classic Red Dot Sight"],["لیزر","OWC Laser - Tactical"],["خشاب","500g Slug"],["دسته عقب","Granulated Grip Tape"]]],
    ["hs0405-mp-ref-1","HS0405","شاتگان","mp",1,[["دهانه","Choke"],["لوله","RTC Extended Light Barrel"],["پرک سلاح","Speed Up Kill"],["لیزر","RTC Laser 1mW"],["دسته عقب","Granulated Grip tape"]]],
    ["hs0405-mp-ref-2","HS0405","شاتگان","mp",2,[["دهانه","Choke"],["لوله","Sewed-Off Barrel (-3 Ammo)"],["قنداق","No Stock"],["لیزر","MIP Laser 5mW"],["دسته عقب","Granulated Grip Tape"]]],
    ["hs0405-br-ref-1","HS0405","شاتگان","br",1,[["دهانه","Choke"],["قنداق","No Stock"],["پرک سلاح","Sleight of Hand"],["لیزر","MIP Laser 5mW"],["خشاب","Tube Extension (+2 Ammo)"]]],
    ["hs2126-mp-ref-1","HS2126","شاتگان","mp",1,[["دهانه","Choke"],["لوله","YKM Heavy Barrel"],["قنداق","YKM Light Stock"],["لیزر","OWC Laser- Tactical"],["دسته جلو","Strike Foregrip"]]],
    ["striker-mp-ref-1","Striker","شاتگان","mp",1,[["دهانه","Choke"],["پرک سلاح","Speed Up Kill"],["لیزر","MIP Laser 5mW"],["خشاب","Fast Reload Reload Case"],["دسته عقب","Stippled Grip Tape"]]],
    ["striker-mp-ref-2","Striker","شاتگان","mp",2,[["دهانه","Choke"],["لوله","Light Barrel (Short)"],["پرک سلاح","Sleight of Hand"],["لیزر","MIP Laser 5mW"],["خشاب","Fast Reload Reload case"]]],
    ["renetti-mp-ref-1","Renetti","سلاح دوم","mp",1,[["دهانه","MIP Light Flash Guard"],["پرک سلاح","Disable"],["لیزر","MIP Laser 5mW"],["خشاب","Large Extended Mag B"],["دسته عقب","Handmade Grip Tape"]]],
    ["renetti-mp-ref-2","Renetti","سلاح دوم","mp",2,[["لوله","OWC Ranger"],["قنداق","Folding Stock"],["لیزر","MIP Laser 5mW"],["خشاب","Large Extended Mag B"],["ماشه","Match Grade Trigger"]]],
    ["50-gs-mp-ref-1",".50 GS","سلاح دوم","mp",1,[["دهانه","RTC Light Muzzle Brake"],["لوله","OWC Marksman"],["خشاب","Extended Mag A"],["دسته عقب","Stippled Grip Tape"],["ماشه","Match Grade Trigger"]]],
    ["50-gs-mp-ref-2",".50 GS","سلاح دوم","mp",2,[["لوله","MIP Extended Light Barrel"],["لیزر","MIP Laser 5mW"],["خشاب","Extended Mag A"],["دسته عقب","Stippled Grip Tape"],["ماشه","Match Grade Trigger"]]],
    ["mw11-mp-ref-1","MW11","سلاح دوم","mp",1,[["دهانه","MIP Light Flash Guard"],["لیزر","OWC Laser -Tactical"],["خشاب","15 Round Reload"],["دسته عقب","Stippled Grip Tape"],["ماشه","Lightweight Trigger"]]],
    ["mw11-mp-ref-2","MW11","سلاح دوم","mp",2,[["دهانه","MIP Light Flash Guard"],["لوله","45 Compact"],["خشاب","15 Round Reload"],["دسته عقب","Stippled Grip Tape"],["ماشه","Lightweight Trigger"]]],
]


def signature(names):
    return tuple(sorted(name.casefold().strip().replace('–', '-') for name in names))


def add_missing_loadouts(apps, schema_editor):
    alias = schema_editor.connection.alias
    builds = apps.get_model('Dpages', 'GameBuild').objects.using(alias)
    pieces = apps.get_model('Dpages', 'BuildPiece').objects.using(alias)
    existing = {}
    for build in builds.filter(mode__in=('mp', 'br')).prefetch_related('pieces'):
        key = (build.item.casefold(), build.mode)
        existing.setdefault(key, set()).add(signature(piece.name for piece in build.pieces.all()))

    for slug, item, category, mode, number, slots in REFERENCE_LOADOUTS:
        key = (item.casefold(), mode)
        names = signature(name for _, name in slots)
        if names in existing.get(key, ()):
            continue
        label = 'مولتی‌پلیر' if mode == 'mp' else 'بتل رویال'
        build, created = builds.get_or_create(slug=slug, defaults={
            'item': item, 'category': category, 'mode': mode,
            'title': f'{label} · ترکیب {number}', 'published': True,
        })
        if created:
            pieces.bulk_create([
                pieces.model(build=build, position=position, slot=slot, name=name)
                for position, (slot, name) in enumerate(slots, 1)
            ])
            existing.setdefault(key, set()).add(names)


class Migration(migrations.Migration):
    dependencies = [('Dpages', '0006_bal27_loadout_details')]
    operations = [migrations.RunPython(add_missing_loadouts, migrations.RunPython.noop)]
