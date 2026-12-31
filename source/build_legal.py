"""The Privacy Policy, How We Use AI and Accessibility Test pages (review X6), written to privacy.html, ai-use.html and accessibility.html.

Every statement describes what the site actually does (see worker/index.js, js/site.js, _headers)
or a practice Solertic approved. Change the words here, then run:

    python3 -B source/build_legal.py && python3 -B source/seo.py
"""
import html, os
from build_work import ROOT, head, header, footer

E = lambda s: html.escape(s, quote=True)
UPDATED = 'December 21, 2026'

PRIVACY = ('Privacy Policy', 'How Solertic Inc. collects, uses and keeps the personal information you share through solertic.com.', [
    ('Who we are', [
        'Solertic Inc. runs solertic.com. Our office is at 100 King Street West, Suite 5700, Toronto, ON M5X 1C7, Canada. '
        'For anything about your personal information, write to <a href="mailto:hello@solertic.com">hello@solertic.com</a>.']),
    ('What we collect through the quote form', [
        'When you send the quote form, we receive your name, your email address and, if you fill them in, your organization, '
        'country or region, who the work is for, your deadline, your budget range and what you need help with.',
        'The instant quote also sends the services you picked, the estimate you saw and when you need the work.',
        'With your brief we also receive the first page of our site you visited, the website that sent you to us and any '
        'campaign tags in the link you followed (such as utm_source). Your browser keeps these only for your visit and sends '
        'them only if you send the form.',
        'Please do not send passwords or confidential files through the form.']),
    ('How the form is handled', [
        'The form is sent by email to hello@solertic.com, through Cloudflare, which hosts our site, and kept in our Microsoft 365 account. Before it is sent, '
        'Cloudflare Turnstile checks that a person, not a script, is sending it, and your IP address is used briefly to limit '
        'how many briefs can be sent in a minute. We count how many briefs arrive each day, without storing who sent them.']),
    ('How we use it', [
        'We use your details only to answer your request: to reply, prepare a quote and, if you go ahead, plan the work with you. '
        'We do not sell your information or add you to a mailing list.']),
    ('Visit statistics and cookies', [
        'We use Cloudflare Web Analytics to count visits and see which pages are read. It does not use cookies or collect '
        'personal information, and it does not follow you across other websites.',
        'Our own pages set no cookies. Cloudflare may set a short-lived security cookie to tell people from automated traffic.']),
    ('How long we keep it', [
        'We keep your brief and our emails with you for as long as we need them to answer you and to keep our business records. '
        'You can ask us to delete them at any time.']),
    ('Your choices', [
        'You can ask to see, correct or delete the personal information we hold about you, or ask how it is used, by writing '
        'to <a href="mailto:hello@solertic.com">hello@solertic.com</a>. We reply within 30 days.']),
    ('Changes', [
        f'If we change this policy, we will update this page and the date below. Last updated {UPDATED}.']),
])

AI = ('How We Use AI', 'How Solertic uses AI tools in client work, and the rules we follow.', [
    ('In our work', [
        'We use AI tools to help with drafting, summarizing, coding and checking work. A person on our team reviews '
        'everything an AI tool produces before it reaches you, and the named lead on your project is responsible for it.']),
    ('With your information', [
        'We do not put your confidential information into AI tools that use it to train their models. If a project needs '
        'an AI tool to work with your data, we agree which tool and what it may see with you first, in writing.']),
    ('In what we deliver', [
        'We tell you when a deliverable includes AI-generated text, images or code. You own what we deliver, as set out in '
        'your quote.']),
    ('When we build AI for you', [
        'When we connect AI to your tools or content, we test it against your real tasks, set clear rules for when a person '
        'takes over, and hand over the rules and a test record, so you know what the tool does.']),
    ('On this website', [
        'This website does not use AI to answer visitors, and the quote form goes to a person on our team.']),
    ('Questions', [
        'Write to <a href="mailto:hello@solertic.com">hello@solertic.com</a>. '
        f'Last updated {UPDATED}.']),
])


# The record of a real test: change it only after testing again, and never list a check that was not made.
TESTED = 'December 31, 2026'
ACCESS = ('Accessibility Test of This Website', 'A dated test of the Solertic website against WCAG 2.1 Level AA: what we tested, what we found, what we fixed and what is still open.', [
    ('Result', [
        f'We tested this website on {TESTED}, against WCAG 2.1 Level AA. We found two issues and fixed both. After the fixes, '
        'the automatic test passed on every page, apart from one warning that we checked by hand. The checks we have not made yet are listed below.',
        'This is a test record, not a certificate or legal advice.']),
    ('What we tested', [
        'Automatic test: all 28 pages of the site, at a computer size (1440 pixels wide) and a phone size (390 pixels wide), with axe-core 4.14.1.',
        'Keyboard: 12 pages, one or more of each kind. We pressed Tab from the top to the end of each page and checked that every link, '
        'button and field can be reached, that the page never traps you, and that the item you are on has a visible outline.',
        'Zoom and spacing: the same 12 pages at 320 pixels wide, which equals 400% zoom on a computer, with normal and with wider text spacing.',
        'Words over pictures and color: on 4 pages, we measured the contrast of the words against the pixels behind them.']),
    ('What we found and fixed', [
        'Contrast (WCAG 1.4.3): the line \u201cI am with a\u2026\u201d, near the end of most pages, had a contrast of 4.14 to 1 against the blue. '
        'The minimum is 4.5 to 1. We made it lighter, and it is now 4.71 to 1.',
        'Text spacing (WCAG 1.4.12): on one project page, a long project name ran off a narrow screen when the text spacing was made wider. It now wraps.',
        'Checked by hand: on the homepage at phone size, the automatic test warned about the contrast of the Menu button, because it does not see '
        'the dark shade over the pictures behind it. We measured the pixels behind the button, and the contrast is at least 9.3 to 1.']),
    ('What we have not tested yet', [
        'We have not yet tested the site with a screen reader, or with people who have disabilities. We have not checked the Word, Excel and PDF files '
        'on the Insights page. We tested with reduced motion turned on.']),
    ('Tell us about a problem', [
        'If something on this site does not work for you, write to <a href="mailto:hello@solertic.com">hello@solertic.com</a>.']),
])


def page(slug, data):
    title, desc, sections = data
    body = ''.join(f'''
      <section class="lg-sec">
        <h2>{E(h)}</h2>
        {''.join(f'<p>{p}</p>' for p in ps)}
      </section>''' for h, ps in sections)
    return head('', f'{title} | Solertic', desc, 'img/feature.jpg') + header('', '') + f'''
<main id="main">
  <section class="pg-hero" data-tone="light" aria-labelledby="page-title">
    <div class="ed-wrap">
      <h1 class="pg-title pg-title--spaced" id="page-title">{E(title)}<span class="mx-stop" data-dot data-dot-at="0.42"></span></h1>
    </div>
  </section>
  <section class="ed-section lg-doc" data-tone="light" aria-label="{E(title)}">
    <div class="ed-wrap">{body}
    </div>
  </section>
</main>
''' + footer('') + '\n</body>\n</html>\n'


if __name__ == '__main__':
    for slug, data in (('privacy', PRIVACY), ('ai-use', AI), ('accessibility', ACCESS)):
        open(os.path.join(ROOT, f'{slug}.html'), 'w').write(page(slug, data))
    print('built privacy.html, ai-use.html and accessibility.html')
