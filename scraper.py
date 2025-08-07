import requests
from bs4 import BeautifulSoup
import datetime
import re

def find_next_meeting_agenda(url):
    """
    Finds the next meeting agenda for a given committee page.
    """
    try:
        response = requests.get(url)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"Error fetching the URL: {e}")
        return None

    soup = BeautifulSoup(response.content, 'html.parser')

    # This is specific to the Frederikssund website structure
    # and will need to be generalized later.

    # Find all links that seem to be meeting links
    meeting_links = soup.find_all('a', href=re.compile(r'\d{4}-\d{2}-\d{2}'))

    agendas = []
    for link in meeting_links:
        match = re.search(r'(\d{4}-\d{2}-\d{2})', link['href'])
        if match and ('dagsorden' in link.text.lower() or 'dagsorden' in link['href'].lower()):
            meeting_date_str = match.group(1)
            meeting_date = datetime.datetime.strptime(meeting_date_str, '%Y-%m-%d').date()
            agendas.append((meeting_date, link['href']))

    # Sort agendas by date, descending, and pick the latest one
    agendas.sort(key=lambda x: x[0], reverse=True)

    if agendas:
        latest_agenda_date, latest_agenda_link = agendas[0]

        # Check if the latest agenda is in the future
        today = datetime.date.today()
        if latest_agenda_date < today:
            return "No upcoming meeting agenda found on the page."

        next_meeting_link = latest_agenda_link
        # Construct the full URL if it's a relative path
        if not next_meeting_link.startswith('http'):
            from urllib.parse import urljoin
            next_meeting_link = urljoin(url, next_meeting_link)

        print(f"Found next meeting page: {next_meeting_link}")
        # Now we need to visit this page to find the actual agenda PDF
        try:
            meeting_page_response = requests.get(next_meeting_link)
            meeting_page_response.raise_for_status()
            meeting_soup = BeautifulSoup(meeting_page_response.content, 'html.parser')

            # Find the PDF link in the "Bilag" (Attachments) section
            agenda_pdf_link = meeting_soup.find('a', href=re.compile(r'\.pdf', re.IGNORECASE), string=re.compile('dagsorden', re.IGNORECASE))
            if not agenda_pdf_link:
                 agenda_pdf_link = meeting_soup.find('a', href=re.compile(r'\.pdf', re.IGNORECASE))


            if agenda_pdf_link:
                agenda_url = agenda_pdf_link['href']
                if not agenda_url.startswith('http'):
                    agenda_url = urljoin(next_meeting_link, agenda_url)
                return agenda_url
            else:
                return f"Could not find a PDF link on the meeting page: {next_meeting_link}"

        except requests.exceptions.RequestException as e:
            return f"Error fetching the meeting page: {e}"

    return "No upcoming meeting agenda found on the page."

if __name__ == '__main__':
    import sys
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        # Default to Frederikssund for testing
        url = "https://www.frederikssund.dk/Politik/Dagsordener-og-referater/Oekonomiudvalgets-moeder"

    agenda_link = find_next_meeting_agenda(url)
    if agenda_link:
        print(f"Next agenda link for {url}:\n{agenda_link}")
