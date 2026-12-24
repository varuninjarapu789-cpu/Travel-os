# User flows

The four flows that matter most. Boxes marked **you decide** are the points where nothing happens without the traveler.

## 1. Plan a trip

```mermaid
flowchart LR
  A[Dates, budget, interests] --> B[AI drafts the trip]
  B --> C[App fills missing nights and adds free time]
  C --> D{Over budget or impossible journeys?}
  D -- Yes --> E[Sent back to AI once] --> F[Trip opens]
  D -- No --> F
  F --> G[Trip check lists anything to review]
```

## 2. Change a trip with the agent

```mermaid
flowchart LR
  A[Ask in plain words] --> B[Agent proposes changes]
  B --> C[Review list, grouped by day and category]
  C --> D{You decide}
  D -- Apply --> E[Trip updated] --> F[Undo if needed]
  D -- Discard --> G[Nothing changes]
```

## 3. Add a booking

```mermaid
flowchart LR
  A[Paste a confirmation email] --> B[Read with AI or built-in rules]
  B --> C{Already in the trip?}
  C -- Same booking --> D[Already added, skipped]
  C -- Matches a planned stay --> E[Attach the confirmation]
  C -- Overlaps another stay --> F[Unticked, review both]
  C -- New --> G[Ticked]
  E --> H{You decide}
  F --> H
  G --> H
  H --> I[Added, with Undo]
```

## 4. Try the public demo

```mermaid
flowchart LR
  A[Open the link or scan the QR code] --> B[Kyoto sample trip]
  B --> C[Try a slower morning]
  C --> D[Review and apply]
  D --> E[Try a sample booking]
  E --> F[Planned stay becomes booked]
  B --> G[Skip and explore freely]
```

The two walkthrough steps work in either order. Reset demo returns to the original trip.

Screen-level detail is in the [handoff spec](HANDOFF_SPEC.md).
