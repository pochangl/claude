---
name: optimize-prefetch
description: Use this skill to enforce prefetch conventions on screens that step through items in order and load data for each. Triggers on mentions of "prefetch", "preload", "load the next", "loading between items", "預載", "預先載入", "下一題", or whenever building a quiz, game round, flashcard deck, slideshow or pager, on web or in an app, whose items each need data from an API.
---

When a user moves through items in order — quiz questions, flashcards, pages, slides — and each needs data of its own, load it before they get there, so moving on shows no loading state. How far ahead to load depends on what the API can return in one request.

## 1. Fetch the Whole Set When One Request Can

First check whether the endpoint takes several items at once (a list of ids, a `set/<a;b;c>/` route): read its filter code or try it, rather than guess from its name. If it does, fetch the data of every item in one request at the start. Decide per endpoint, as one screen may use both kinds.

- **Correct:** a 10-question round loads all 10 questions' level labels with one `set/<ids>/` request.
- **Incorrect:** one request per question to an endpoint that accepts a list of ids.

## 2. Otherwise Prefetch Only the Next Item

If the endpoint takes one item per request, load the current item, then the next one while the user is on the current one, and move one ahead at each step. Do not send a request for every item up front: it is a burst of requests, many for items the user may never reach.

- **Correct:** while question 3 is on screen, question 4's examples load in the background.
- **Incorrect:** firing 10 questions × 2 requests when the round opens; or starting to load question 4 only once the user is on it.
