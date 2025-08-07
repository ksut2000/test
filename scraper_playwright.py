import asyncio
from playwright.async_api import async_playwright

async def get_committee_id(url, committee_name):
    """
    Uses Playwright to find the ID of a committee on a dynamically loaded page.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        try:
            await page.goto(url, wait_until='networkidle')

            # Find the a tag with the matching committee name
            link = await page.query_selector(f'a:has-text("{committee_name}")')

            if link:
                committee_id = await link.get_attribute('data-value')
                return committee_id
            else:
                return f"Committee '{committee_name}' not found."

        except Exception as e:
            return f"An error occurred: {e}"
        finally:
            await browser.close()

async def get_page_html(url):
    """
    Uses Playwright to get the full HTML of a page.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        try:
            await page.goto(url, wait_until='networkidle')
            content = await page.content()
            return content
        except Exception as e:
            return f"An error occurred: {e}"
        finally:
            await browser.close()

from bs4 import BeautifulSoup
import datetime

def find_latest_agenda_on_albertslund_page(html):
    """
    Parses the HTML of an Albertslund committee page to find the latest agenda.
    """
    soup = BeautifulSoup(html, 'html.parser')
    meeting_links = soup.find_all('a', class_='searchresult')

    agendas = []
    for link in meeting_links:
        link_text = link.find('strong').text.strip()
        if 'dagsorden' in link_text.lower():
            date_text = link.find(class_='col-sm-3').text.strip()
            # Date format is dd/mm/yyyy
            meeting_date = datetime.datetime.strptime(date_text, '%d/%m/%Y').date()
            agendas.append((meeting_date, link['href']))

    if not agendas:
        return "No agendas found on the page."

    # Sort by date descending to find the latest
    agendas.sort(key=lambda x: x[0], reverse=True)

    latest_date, latest_link = agendas[0]

    # Check if the latest agenda is in the future
    if latest_date < datetime.date.today():
        return "No upcoming meeting agenda found on the page."

    return latest_link

async def find_agenda_for_committee(base_url, committee_name):
    """
    Finds the next meeting agenda for a specific committee on a FirstAgenda website.
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch()
        page = await browser.new_page()
        try:
            await page.goto(base_url, wait_until='networkidle')
            link = await page.query_selector(f'a:has-text("{committee_name}")')

            if not link:
                return f"Committee '{committee_name}' not found on {base_url}"

            committee_id = await link.get_attribute('data-value')
            committee_url = f"{base_url}?request.kriterie.udvalgId={committee_id}"

            await page.goto(committee_url, wait_until='networkidle')
            html = await page.content()

            agenda_link = find_latest_agenda_on_albertslund_page(html)

            if agenda_link and agenda_link.startswith('/vis'):
                from urllib.parse import urljoin
                return urljoin(base_url, agenda_link)
            else:
                return agenda_link # This will be the "not found" message
        except Exception as e:
            return f"An error occurred while scraping {base_url}: {e}"
        finally:
            await browser.close()

async def main():
    first_agenda_sites = [
        "https://dagsordner.albertslund.dk/",
        "https://dagsordener.alleroed.dk/",
        "https://dagsorden.assens.dk",
        "https://dagsorden.ballerup.dk",
        "https://dagsordener.brk.dk/",
        "https://dagsordener.brondby.dk/",
        "https://dagsordener.bronderslev.dk/",
        "https://dagsordener.dragoer.dk/",
        "https://dagsordener.egedalkommune.dk/",
        "https://dagsordener.esbjergkommune.dk/",
        "https://dagsordener.fanoe.dk/",
        "https://dagsordener.favrskov.dk/",
        "https://dagsordener.faxekommune.dk",
        "https://dagsordener.fredensborg.dk/",
        "https://dagsordner.fredericia.dk/",
        "https://dagsordener.frederiksberg.dk/",
        "https://dagsordener.frederikshavn.dk/",
        "https://dagsordener.fmk.dk/",
        "https://dagsordener.gentofte.dk/",
        "https://dagsordener.gladsaxe.dk/",
        "https://dagsorden.glostrup.dk/",
        "https://dagsordener.greve.dk/",
        "https://dagsordener.gribskov.dk/",
        "https://dagsordener.guldborgsund.dk/",
        "https://dagsordener.haderslev.dk/",
        "https://dagsorden.halsnaes.dk/",
        "https://dagsordener.helsingor.dk/",
        "https://dagsordener.herlev.dk/",
        "https://dagsordener.www.herning.dk/",
        "https://dagsordener.www.hillerod.dk/",
        "https://dagsordener.hjoerring.dk/",
        "https://dagsordener.holbaek.dk/",
        "https://dagsordener.www.holstebro.dk/",
        "https://dagsordener.horsens.dk/",
        "https://dagsordener.hvidovre.dk/",
        "https://dagsordener.www.htk.dk/",
        "https://dagsordener.www.horsholm.dk/",
        "https://dagsordener.ikast-brande.dk/",
        "https://dagsordener.ishoj.dk/",
        "https://dagsordener.www.jammerbugt.dk/",
        "https://dagsordener.www.kalundborg.dk/",
        "https://dagsordener.kerteminde.dk/",
        "https://dagsordener.www.kolding.dk/",
        "https://dagsordener.www.kk.dk/",
        "https://dagsordener.www.koege.dk/",
        "https://dagsordener.langelandkommune.dk/",
        "https://dagsordener.www.lejre.dk/",
        "https://dagsordener.lemvig.dk/",
        "https://dagsordener.www.lolland.dk/",
        "https://dagsordener.www.ltk.dk/",
        "https://dagsordener.www.laesoe.dk/",
        "https://dagsordener.www.mariagerfjord.dk/",
        "https://dagsordener.middelfart.dk/",
        "https://dagsordener.www.mors.dk/",
        "https://dagsordener.norddjurs.dk/",
        "https://dagsordener.www.nordfynskommune.dk/",
        "https://dagsordener.www.nyborg.dk/",
        "https://dagsordener.www.naestved.dk/",
        "https://dagsordener.www.odder.dk/",
        "https://dagsordener.www.odense.dk/",
        "https://dagsordener.odsherred.dk/",
        "https://dagsordener.www.randers.dk/",
        "https://dagsordener.rebild.dk/",
        "https://dagsordener.www.rksk.dk/",
        "https://dagsordener.ringsted.dk/",
        "https://dagsordener.roskilde.dk/",
        "https://dagsordener.www.rudersdal.dk/",
        "https://dagsordener.www.rk.dk/",
        "https://dagsordener.www.samsoe.dk/",
        "https://dagsordener.silkeborg.dk/",
        "https://dagsordener.www.skanderborg.dk/",
        "https://dagsordener.skive.dk/",
        "https://dagsordener.www.slagelse.dk/",
        "https://dagsordener.www.solrod.dk/",
        "https://dagsordener.soroe.dk/",
        "https://dagsordener.stevns.dk/",
        "https://dagsordener.www.struer.dk/",
        "https://dagsordener.www.svendborg.dk/",
        "https://dagsordener.www.syddjurs.dk/",
        "https://dagsordener.sonderborgkommune.dk/",
        "https://dagsordener.www.thisted.dk/",
        "https://dagsordener.toender.dk/",
        "https://dagsordener.www.taarnby.dk/",
        "https://dagsordener.www.vallensbaek.dk/",
        "https://dagsordener.www.vardekommune.dk/",
        "https://dagsordener.vejen.dk/",
        "https://dagsordener.www.vejle.dk",
        "https://dagsordener.vesthimmerland.dk/",
        "https://dagsordener.viborg.dk/",
        "https://dagsordner.vordingborg.dk/",
        "https://dagsordener.www.aeroekommune.dk/",
        "https://dagsordener.aabenraa.dk/",
        "https://dagsordener.aalborg.dk/",
        "https://dagsordener.aarhus.dk/"
    ]

    committee_name = 'Økonomiudvalget'
    found_agendas = []

    for site in first_agenda_sites:
        print(f"Scraping {site}...")
        agenda = await find_agenda_for_committee(site, committee_name)
        if agenda and "not found" not in agenda.lower() and "error" not in agenda.lower():
            found_agendas.append(agenda)
            print(f"  -> Found agenda: {agenda}")
        else:
            print(f"  -> {agenda}")

    if found_agendas:
        print("\n--- Found Agendas ---")
        for agenda in found_agendas:
            print(agenda)
    else:
        print("\nCould not find any upcoming agendas for 'Økonomiudvalget' on any of the specified websites.")

if __name__ == '__main__':
    asyncio.run(main())
