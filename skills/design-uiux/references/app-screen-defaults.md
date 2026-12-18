# App screen defaults

James's defaults for product screens (web app or mobile app, not landing
pages). Each one is here because a round was drawn without it and he had to
ask. A documented project rule or a shipped component overrides any of them
(SKILL.md, "Project truth"). Cite the ID in the
board note or the handoff when a rule decides something.

## Contents

- [AS-1 Few actions per screen](#as-1-few-actions-per-screen)
- [AS-2 Optimistic, with undo](#as-2-optimistic-with-undo)
- [AS-3 An area's views are pages](#as-3-an-areas-views-are-pages)
- [AS-4 An overview leads with charts](#as-4-an-overview-leads-with-charts)
- [AS-5 A media product is drawn in media](#as-5-a-media-product-is-drawn-in-media)
- [AS-6 A new page is the last resort](#as-6-a-new-page-is-the-last-resort)
- [Check before showing](#check-before-showing)

## AS-1 Few actions per screen

Every standing button is a decision the user has to make before doing
anything, so a screen of reasonable buttons still overloads.

| Instead of | Draw |
| --- | --- |
| An Open, Edit or "Pick this" button on a card | The card is the button |
| The same action repeated on every card or row | The action inside the opened item |
| A choice followed by a Continue button, in a stepped flow | Picking advances; a completed step is the way back |
| Every option of a setting laid out as pills | One row showing the current value, which opens the options |
| A "Save draft" button | Autosave and a quiet "saved" |
| Rare actions (copy, export, duplicate) in the header | A `⋯` menu |
| Filters on a list short enough to scan | No filter until the content needs one |
| A labelled Cancel or Close on a web dialog with no decision to make | An `×` (confirms and mobile modals keep Cancel) |

At most one primary action per screen, and none while there is nothing to
confirm yet. This does not remove required paths: a gesture keeps its visible
and assistive path, and a multi-select or a final commit (send, pay, add to
queue) keeps its button.

## AS-2 Optimistic, with undo

The default is: do it immediately and let the user take it back. A confirm
dialog taxes every correct action to catch the rare wrong one.

1. Draw the result state at once, with a toast that names what happened and
   carries Undo ("Added to queue · Goes out today at 9:00 · Undo"). On
   desktop, `⌘Z` does the same.
2. Undo restores the previous position, time and content exactly.
3. A reversible delete is soft for the undo window and has no confirm.
4. Specify the failure: the UI rolls back, says so, offers Retry, and keeps
   what the user typed.
5. An outward send the product can hold (publish now, send a message) waits a
   short, stated window with Undo before it leaves.
6. A confirm is left for what can be neither undone nor held: a payment, a
   hard delete the backend cannot restore, or an unknown backend behaviour.
   Gate 9 in [critique and proof](critique-and-proof.md) owns that boundary.

## AS-3 An area's views are pages

In a web or desktop app with a sidebar, the views of an area (Queue,
Calendar, Drafts, Sent) are sub pages in that sidebar, each with a URL,
grouped under short labels when there are more than about four. Tabs hide
siblings and stack: area tabs over a List/Calendar switch over status tabs is
three rows to read before the content.

Chips that filter the page you are already on (All, Slideshows, Video) are
not views and stay chips. Mobile top-level bottom tabs are unaffected.

## AS-4 An overview leads with charts

A page whose job is to report how something is going (a product or workspace
overview, an admin Home, an area's landing page) is drawn
with charts in the first round, without being asked. Write the one question
the page answers first ("is posting turning into paying users?"), then pick
the charts that answer it: a short KPI row with trends, then one to three
charts. A list of links or recent items is not an overview.

Label invented numbers as sample data, and name in the handoff which data
source each chart needs. A consumer Home or feed is not an overview and gets
no unrequested charts. Name the source because a chart with no source cannot be built.
Chart form and honesty: [dashboard data](dashboard-data.md).

## AS-5 A media product is drawn in media

When the objects in the product are images or video (posts, photos, listings,
templates), every surface shows the media itself: pickers, lists, queues,
calendars, history, the empty slot. A row of titles describing posts is a
wireframe of that product and will be rejected.

For any product, media or not: when James names a reference product, open it and look at its actual UI
(screenshots, product pages, a demo) before drawing. Reading about its
features produces the right feature list in the wrong interface. If it cannot
be viewed, say so before drawing.

## AS-6 A new page is the last resort

A feature idea arrives sounding like a noun, and a noun is easy to turn into a
sidebar item. Before drawing a new page, route or nav entry for an addition to
an existing app, name the screen or object that could carry it, and take the
first of these that does the job:

| The idea is | Draw it as | Example |
| --- | --- | --- |
| A new kind of something the app already lists | Items in that list, or a section at its top | "Moments" (a sale, a release) became a "Just happened" section in Assets |
| An insight with one obvious next step | An indicator, banner or card on a screen already visited, with that one action | "Do more of this" became "4× your usual" plus Remix this |
| A new way to start a flow that exists | An entry into that flow, from the object that triggers it | Clicking an asset opens the existing pick 1 of 3 |
| One more part of what is already edited | A field or section in the existing editor | A first reply becomes a second text box in the composer |

A new page needs a stated reason none of the four works, usually its own
collection of objects that people return to and manage. A new view of an
existing area (Drafts beside Queue and Sent, a Calendar of the same posts) is
AS-3's case: it is a sub page and needs no other reason.

Placement is open when two or more existing screens could carry the feature:
the options to show are then those placements, each drawn on the real screen.
When only one screen fits, recommend it and say why the others do not. A home
James already named fixes the placement only; SKILL.md step 4 still applies,
so the options vary within that screen and you wait for the pick. This also
holds for proposals: each proposed feature names its home.

## Check before showing

Run on the capture of each board; every line should be true. A false line is
fixed before publishing, except in a small fix or outside the scope James
named: there, change nothing and name the miss in one line of the reply.

- [ ] No standing button could instead be the card itself, sit in the opened
      item, or go in `⋯`.
- [ ] At most one button is primary-styled.
- [ ] No action repeats once per card or row.
- [ ] No action shows a confirm where AS-2 gives it Undo.
- [ ] In an app with a sidebar, an area's views are sub pages, not tabs.
- [ ] An overview (AS-4) has a chart above the fold.
- [ ] Where the product's objects are media, the media is visible.
- [ ] Every new page, route or nav item has a stated reason no existing screen
      can carry it (AS-6).
