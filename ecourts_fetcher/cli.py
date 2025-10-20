import click
from ecourts_scraper import fetch_case_details, check_listing_today, download_cause_list
import json
import os

@click.group()
def cli():
    pass

@cli.command()
@click.option("--cnr", help="CNR Number")
@click.option("--case_type", help="Case Type")
@click.option("--case_no", help="Case Number")
@click.option("--year", help="Case Year")
@click.option("--download", is_flag=True, help="Download case PDF if available")
def case(cnr, case_type, case_no, year, download):
    case_text = fetch_case_details(cnr, case_type, case_no, year)
    if not case_text:
        click.echo("❌ Case not found or error occurred.")
        return

    listed_for = check_listing_today(case_text)
    if listed_for:
        click.echo(f"✅ Case is listed {listed_for}")
    else:
        click.echo("📄 Case not listed today or tomorrow.")

    os.makedirs("output", exist_ok=True)
    with open("output/case_result.json", "w", encoding="utf-8") as f:
        json.dump({"listed_for": listed_for, "raw_text": case_text}, f, indent=2)
    click.echo("💾 Result saved to output/case_result.json")

@cli.command()
@click.option("--today", is_flag=True, help="Download today's cause list")
@click.option("--tomorrow", is_flag=True, help="Download tomorrow's cause list")
def causelist(today, tomorrow):
    from datetime import datetime, timedelta

    date = datetime.now()
    if tomorrow:
        date += timedelta(days=1)

    date_str = date.strftime("%d-%m-%Y")
    download_cause_list(date_str, f"cause_list_{date_str}.json")

if __name__ == "__main__":
    cli()
