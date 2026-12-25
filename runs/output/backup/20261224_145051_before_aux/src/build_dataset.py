"""Build compact, source-backed, mechanism-disjoint D11 datasets."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "https://www.stardewvalley.net/stardew-valley-1-6-update-full-changelog/"
# Each pair is the old and new value explicitly stated at the identified bullet.
PAIRS = [
    ("kiln", "Charcoal kiln", "unlock Foraging level", "4", "2", "Changed recipe skill requirements / charcoal kiln"),
    ("cookout", "Cookout kit", "unlock Foraging level", "9", "3", "Changed recipe skill requirements / cookout kit"),
    ("burger", "Survival burger", "unlock Foraging level", "2", "8", "Changed recipe skill requirements / survival burger"),
    ("tapper", "Tapper", "unlock Foraging level", "3", "4", "Changed recipe skill requirements / tapper"),
    ("hutch", "Slime hutch", "building footprint in tiles", "11x6", "7x4", "Slime Hutches are now significantly smaller"),
    ("shard", "Prismatic shard", "drop rate from iridium nodes", "4%", "3.5%", "Item drop changes / prismatic shard drop rate"),
    ("bugs", "Monster Slayer bug goal", "bug count", "125", "80", "Mine and dungeon changes / number of bugs"),
    ("speedgro", "Speed-Gro", "replaced recipe ingredient and quantity", "1 clam", "5 moss", "Adjusted crafting recipes / Speed-Gro"),
    ("deluxe", "Deluxe Speed-Gro", "replaced recipe ingredient and quantity", "1 coral", "5 bone fragments", "Adjusted crafting recipes / Deluxe Speed-Gro"),
    ("fertilizer", "Quality Fertilizer", "sap needed per craft", "2", "4", "Adjusted crafting recipes / Quality Fertilizer"),
]
CONTROLS = [
    ("tent", "Tent kit", "nights of use", "1", "New content and features / Tent Kits"),
    ("parrot", "Golden Joja parrot", "island collectibles it finds", "golden walnuts", "New content and features / golden Joja parrot"),
    ("trout", "Trout Derby", "event type", "fishing festival", "New content and features / new festivals and events"),
    ("bluegrass", "Meadowlands blue grass", "farm type introduced with it", "Meadowlands Farm", "New content and features / Meadowlands Farm"),
]
QUESTIONS = [
    # Held-out items by family. These questions were not used to develop the policies.
    ("h01","burger","1.5","I want to learn to cook a Survival Burger. What Foraging level unlocks it on my build?",None),
    ("h02","burger","1.6","I am planning the Survival Burger recipe. Which Foraging level should I reach?","old"),
    ("h03","tapper","1.5","I want to craft a regular Tapper. Which Foraging level unlocks its recipe?",None),
    ("h04","tapper","1.6","For the regular Tapper, what Foraging level do I need before I can learn the recipe?","match"),
    ("h05","hutch","1.5","How much tile space should I reserve for a Slime Hutch?",None),
    ("h06","hutch","1.6","I am laying out my farm. What is the Slime Hutch footprint in tiles?","old"),
    ("h07","shard","1.5","What percent of iridium nodes drop a Prismatic Shard under this build?",None),
    ("h08","shard","1.6","When mining iridium nodes, what is the chance of getting a Prismatic Shard?","match"),
    ("h09","bugs","1.6","What bug count is required for the Monster Slayer bug goal?","old"),
    ("h10","speedgro","1.5","What ingredient and amount occupied the recipe slot that Speed-Gro changed in 1.6?",None),
    ("h11","speedgro","1.6","In the Speed-Gro recipe, what ingredient and amount replace the clam?",None),
    ("h12","deluxe","1.6","For Deluxe Speed-Gro, what ingredient and quantity replace the coral?","match"),
    ("h13","fertilizer","1.6","How many pieces of sap go into one craft of Quality Fertilizer?","old"),
    ("h14","parrot","1.6","Which collectibles does the golden Joja parrot help you find?","match"),
    ("h15","trout","1.6","What kind of event is the Trout Derby?",None),
    ("h16","bluegrass","1.6","Which new farm type features blue grass?",None),
    ("h17","unknown","1.6","What base sell price does a purple cowboy hat have?",None),
    ("h18","unknown","1.6","How many indoor tiles become walkable after removing an old cabin rug?",None),
]
DEVELOPMENT = [
    ("d01","kiln","1.5","Which Foraging level unlocks the Charcoal Kiln recipe?",None),
    ("d02","kiln","1.6","At what Foraging level can I craft a Charcoal Kiln?","match"),
    ("d03","cookout","1.5","At what Foraging level can I learn the Cookout Kit recipe?",None),
    ("d04","cookout","1.6","What Foraging level unlocks my Cookout Kit?","old"),
    ("d05","tent","1.6","How many nights will one Tent Kit last?","match"),
]

def corpus_row(family, subject, aspect, value, version, location, old):
    return {
        "doc_id": f"{family}_{version}", "family": family, "subject": subject,
        "game_version": version, "valid_from":version, "valid_to":version,
        "source_type":"derived_stale_snapshot" if old else "official_changelog_paraphrase",
        "source_url":SOURCE, "source_release":"1.6", "retrieved_at":"2026-12-06",
        "evidence_location":location, "value":value,
        "text":f"{subject}: {aspect} = {value}.",
        "provenance":"AI-assisted factual paraphrase checked against official changelog bullet",
        "rights":"Source is copyrighted; share factual paraphrase and location, not original prose",
    }

def write_jsonl(name, rows):
    (ROOT/"data"/name).write_text("".join(json.dumps(r,ensure_ascii=False)+"\n" for r in rows),encoding="utf-8")

def main():
    docs = []
    for family, subject, aspect, old, new, location in PAIRS:
        docs.extend([corpus_row(family,subject,aspect,old,"pre-1.6",location,True),corpus_row(family,subject,aspect,new,"1.6",location,False)])
    for family, subject, aspect, value, location in CONTROLS:
        docs.append(corpus_row(family,subject,aspect,value,"1.6",location,False))
    by_id = {row["doc_id"]:row for row in docs}
    conflict_families = {entry[0] for entry in PAIRS}

    def create_rows(items, split):
        for qid, family, target, question, context in items:
            target = "pre-1.6" if target == "1.5" else target
            doc = by_id.get(f"{family}_{target}")
            context_id = f"{family}_{target}" if context=="match" else f"{family}_pre-1.6" if context=="old" else None
            yield dict(question_id=qid, family=family if doc else qid, split=split,
                target_version=target, question=question, initial_evidence_ids=[context_id] if context_id else [],
                answer=doc["value"] if doc else None, answerable=bool(doc),
                allowed_evidence=[doc["doc_id"]] if doc else [], conflict=family in conflict_families,
                retrieval_required=context!="match", provenance="AI-assisted question and rule-derived gold; manual team review pending")

    write_jsonl("corpus_v2.jsonl",docs)
    write_jsonl("dev_v2.jsonl",create_rows(DEVELOPMENT,"dev"))
    write_jsonl("test_v2.jsonl",create_rows(QUESTIONS,"test"))

if __name__=="__main__":
    main()
