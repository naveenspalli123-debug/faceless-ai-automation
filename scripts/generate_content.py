
import json
from datetime import date
from pathlib import Path

CONTENT = [
    {
        "category": "Motivation",
        "title": "చిన్న అడుగు… పెద్ద మార్పు!",
        "hook": "నీ జీవితం మారాలంటే ఒక పెద్ద అవకాశం కోసం ఎదురు చూడకు!",
        "body": "ప్రతిరోజూ చేసే చిన్న ప్రయత్నమే రేపటి పెద్ద విజయానికి పునాది. రోజుకు ఒక మంచి అలవాటు మొదలుపెట్టు. వేగం ముఖ్యం కాదు… ఆగకుండా ముందుకు వెళ్లడమే ముఖ్యం.",
        "ending": "ఈరోజు నువ్వు మొదలుపెట్టే చిన్న అడుగు ఏది?"
    },
    {
        "category": "Amazing Facts",
        "title": "నీ మెదడు గురించి ఒక ఆసక్తికర విషయం",
        "hook": "మన మెదడు ఎంత అద్భుతంగా పనిచేస్తుందో తెలుసా?",
        "body": "మన మెదడు కొత్త విషయాలు నేర్చుకున్నప్పుడు నాడీ కణాల మధ్య సంబంధాలు మారుతూ ఉంటాయి. అందుకే సాధన, పునరావృతం నేర్చుకోవడంలో కీలకం.",
        "ending": "ఇలాంటి సైన్స్ విషయాల కోసం ఫాలో అవ్వండి!"
    },
    {
        "category": "AI and Tech",
        "title": "AI నీ పనిని ఎలా సులభం చేస్తుంది?",
        "hook": "రోజూ చేసే పనుల్లో AI నీకు సహాయం చేయగలదా?",
        "body": "ఒక email draft చేయడం, పెద్ద text‌ను సంక్షిప్తం చేయడం, కొత్త ideas కనుగొనడం వంటి పనుల్లో AI tools సహాయపడతాయి. కానీ వచ్చిన సమాచారాన్ని నిజమో కాదో మనమే పరిశీలించాలి.",
        "ending": "నువ్వు ఏ పనికి AI వాడుతున్నావు?"
    },
    {
        "category": "History and Mystery",
        "title": "చరిత్రలోని ఒక ఆసక్తికర ప్రశ్న",
        "hook": "పాత కాలంలో ప్రజలు సమయాన్ని ఎలా తెలుసుకునేవారు?",
        "body": "గడియారాలు అందరికీ అందుబాటులోకి రాకముందు సూర్యుడి నీడను ఉపయోగించే సూర్య గడియారాలు సమయాన్ని అంచనా వేయడానికి ఉపయోగించేవారు.",
        "ending": "ఇంకా ఇలాంటి చరిత్ర విషయాలు కావాలా?"
    },
    {
        "category": "Money and Business",
        "title": "డబ్బు విషయంలో ఈ అలవాటు ఉపయోగపడుతుంది",
        "hook": "నెలాఖరులో డబ్బు ఎక్కడికి పోయిందో అర్థం కావట్లేదా?",
        "body": "కొన్ని రోజులు నీ ఖర్చులను రాసుకో. అవసరమైన ఖర్చులు, ఇష్టపూర్వక ఖర్చులు వేరు చేయి. ఎక్కడ తగ్గించవచ్చో అప్పుడు స్పష్టంగా తెలుస్తుంది.",
        "ending": "ఈరోజు నుంచే ఖర్చులను track చేయడం మొదలుపెట్టు!"
    },
    {
        "category": "Motivation",
        "title": "ఓటమి అంటే ముగింపు కాదు",
        "hook": "ఒకసారి ఓడిపోయావని నీ సామర్థ్యం తగ్గిపోదు!",
        "body": "ఓటమి తర్వాత ఏం తప్పు జరిగిందో తెలుసుకోవడం ముఖ్యం. అదే తప్పును మళ్లీ చేయకుండా నేర్చుకుంటే ప్రతి ప్రయత్నం నిన్ను మెరుగుపరుస్తుంది.",
        "ending": "మళ్లీ ప్రయత్నించడానికి సిద్ధమా?"
    },
    {
        "category": "Amazing Facts",
        "title": "ఆక్టోపస్‌కు మూడు గుండెలు!",
        "hook": "ఒక సముద్ర జీవికి మూడు గుండెలు ఉంటాయని తెలుసా?",
        "body": "ఆక్టోపస్‌కు మూడు గుండెలు ఉంటాయి. వాటిలో రెండు గుండెలు మొప్పలకు రక్తాన్ని పంపుతాయి. మరొకటి శరీరంలోని మిగతా భాగాలకు రక్తాన్ని పంపుతుంది.",
        "ending": "ఇది నీకు ముందే తెలుసా? కామెంట్ చేయి!"
    },
    {
        "category": "AI and Tech",
        "title": "AI సమాధానాన్ని నమ్మే ముందు ఇది చేయి",
        "hook": "AI చెప్పిందంతా నిజమే అనుకుంటున్నావా?",
        "body": "AI కొన్నిసార్లు తప్పు సమాచారాన్ని కూడా నమ్మకంగా చెప్పవచ్చు. ముఖ్యమైన విషయాలకు నమ్మదగిన sources‌తో cross-check చేయడం తప్పనిసరి.",
        "ending": "తెలివిగా AI వాడు… blindగా నమ్మకు!"
    },
    {
        "category": "History and Mystery",
        "title": "పిరమిడ్ల గురించి నీకు తెలుసా?",
        "hook": "ప్రాచీన ఈజిప్ట్ పిరమిడ్లు ఇప్పటికీ ఎందుకు ఆశ్చర్యపరుస్తాయి?",
        "body": "పిరమిడ్ల నిర్మాణం ప్రాచీన ఈజిప్ట్ ప్రజల ఇంజినీరింగ్, ప్రణాళిక, శ్రమను చూపిస్తుంది. వాటి నిర్మాణ పద్ధతులపై పరిశోధనలు ఇప్పటికీ కొనసాగుతున్నాయి.",
        "ending": "చరిత్రలో నీకు ఇష్టమైన కట్టడం ఏది?"
    },
    {
        "category": "Money and Business",
        "title": "ఆదాయం వచ్చిన వెంటనే ఈ పని చేయి",
        "hook": "డబ్బు మిగిలితేనే save చేస్తానని అనుకుంటున్నావా?",
        "body": "ఆదాయం వచ్చినప్పుడు ముందుగా పొదుపు కోసం ఒక చిన్న మొత్తాన్ని పక్కన పెట్టే అలవాటు ఉపయోగపడుతుంది. నీ అవసరాలు, ఆదాయానికి తగ్గట్టుగా లక్ష్యాన్ని నిర్ణయించుకో.",
        "ending": "చిన్న మొత్తంతో అయినా ఈరోజే మొదలుపెట్టు!"
    }
]

def main():
    today = date.today()
    item = CONTENT[today.toordinal() % len(CONTENT)]

    hashtags = [
        "#TeluguShorts",
        "#TeluguFacts",
        "#TeluguViral",
        "#Telugu",
        "#Shorts"
    ]

    result = {
        "date": today.isoformat(),
        "language": "Telugu",
        "daily_target": 1,
        "category": item["category"],
        "title": item["title"],
        "hook": item["hook"],
        "script": item["hook"] + " " + item["body"] + " " + item["ending"],
        "caption": item["title"] + " — " + item["ending"],
        "hashtags": hashtags,
        "video_format": "9:16",
        "estimated_duration": "30-45 seconds"
    }

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)

    json_path = output_dir / f"{today.isoformat()}.json"
    md_path = output_dir / f"{today.isoformat()}.md"

    json_path.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    markdown = f"""# {result['title']}

**Date:** {result['date']}
**Category:** {result['category']}
**Language:** Telugu
**Format:** 9:16

## Voiceover Script

{result['script']}

## Caption

{result['caption']}

## Hashtags

{' '.join(result['hashtags'])}
"""

    md_path.write_text(markdown, encoding="utf-8")

    print("CONTENT GENERATED SUCCESSFULLY")
    print("Category:", result["category"])
    print("Title:", result["title"])
    print("JSON:", json_path)
    print("Markdown:", md_path)

if __name__ == "__main__":
    main()
