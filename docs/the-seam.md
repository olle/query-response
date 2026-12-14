# The seam

[The introduction](introduction.md) describes the pattern. This is about the
places where it touches the rest of a system.

Two bounded contexts meet somewhere. In most architectures the meeting point is a
call: one side reaches into the other, and the boundary becomes a dependency.
Query/Response puts something smaller in that spot — a query — and lets both
sides stand apart. That meeting point is the seam, and the query is what crosses
it.

A seam is a good place to have a dependency, because it can be moved. The rest of
this document is about how to keep it honest.

## The good properties

Query/Response holds a small set of properties in every situation. They are why
the pattern is worth choosing even before you use it to its full extent.

- **Express a need, not a dependency.** A query names what is wanted, not who
  provides it.
- **Replaceable responders.** Nothing in the query ties it to a particular
  provider. Whoever answers can be swapped, or can stop answering, without the
  query changing.
- **An open, optional responder set.** Many participants may answer. None is
  obliged to.
- **Silence is information.** An unanswered query is a finding, not a failure. It
  tells you something about the system or the organization.
- **The asker keeps sovereignty.** It decides how long to wait, validates what it
  receives, and decides what to do about duplicates and contradictions.
- **A small, explicit, honest contract.** The seam is visible. It is not hidden
  inside an endpoint or a library.
- **Transport and direction do not matter.** The pattern outlives the mechanism.
  A broker, a log, or a queue is a decision the implementation makes, not the
  pattern.

The fourth property is the one that unsettles people, and the one that matters
most. Query/Response never promises an answer. It moves the hard questions — how
long to wait, what to do when nothing arrives, whom to trust — out into the open,
where they can be seen and decided. That is the honesty the pattern is built on.

## The honest tension

The good properties come at a price, and the price is semantic. A query has to
mean something, to both sides. Two contexts rarely mean the same thing by the
same word, and no pattern can make them. So somewhere, someone has to reconcile
the difference.

That reconciliation has a direction. Either the asker writes its query in the
responder's language, or the responder reads the query in the asker's language,
or both meet in a language they share. In each case, one party does more of the
work of understanding the other. The pattern does not choose for you. It only
makes the choice visible.

We will call this **who conforms to whom**. It is a more relaxed way to talk
about context mapping than naming a pattern for every relationship, and it asks
the honest question directly: whose language is this, and who is adapting?

The answer is not permanent. A seam that starts with the responder adapting can
later settle on a shared language, or harden into a published one. Because the
query is the contract, the seam can move without a rewrite.

## The three modes

There are three places a seam tends to settle. Each is a real choice with a real
cost.

### Asker conforms

The responder owns the language. It publishes the shape of the queries it accepts
and the answers it returns, and every asker writes in those terms.

This is the **Open Host Service with a Published Language**. The responder owns a
published language and the capability behind it, and anyone who can speak the
language may ask. The address where queries are published is the coordination
point for that contract, not the capability itself. The cost of translation is
paid once, by the responder, when it publishes; after that it is amortized
across every asker. But each asker adopts the responder's terms, and with them
the responder's model of the world.

It is the most open mode, and the one that scales best. It is also the one that
most rewards generosity: a published language that is genuinely open, well
documented, and versioned with care invites use, while one that is gatekept
quietly pushes askers back to bespoke arrangements.

Example: a pricing capability publishes `PriceOf(sku)` and the shape of a price
answer. Any context that needs a price asks in those terms. The asker inherits
the pricing context's distinctions — list price, effective price, currency —
whether or not it would have drawn them the same way.

### Responder conforms

The asker owns the language. It writes its query in its own Ubiquitous Language,
and the responder translates it into its own model to answer.

This is an **Anticorruption Layer on the responder's side**, and an inverted
version of the classic customer/supplier relationship. It is easy to start: an
asker asks in the words it already uses. The cost lands on the responder, though,
and it lands again for each new asker and each new phrasing. A responder that
serves many askers in many dialects spends its life translating.

This mode is a good on-ramp and a poor resting place. It works best when the
askers are few or the relationship is close, and it should be seen as a stage on
the way to a language the responder can own. Left too long, it calcifies into a
set of private bargains — each asker with its own terms, each one a small
dependency in disguise.

Example: a new team asks "how much does it cost?" in its own words. The pricing
responder maps that to its model and answers. Fine for one asker; a burden by the
tenth.

### Both conform

Neither side owns the language. Both accept a language they share, and both do
the work of keeping it meaningful.

This is a **Shared Kernel** or a co-owned **Published Language**, and it is the
shape a mature domain often takes. The cost moves from any one party to the
collective: someone has to curate the language, version it, and decide what
belongs in it. That governance is real work, and it needs the trust to disagree
well. Done carelessly it drifts; done well it gives a whole area of the business
one way to talk about its questions.

It is the most balanced mode, and the least automatic. It rewards collaboration
and punishes neglect.

Example: pricing, checkout, and finance agree on a shared notion of price,
expressed once in a catalog they co-own. All three ask and answer in the same
terms, and a change to the meaning is a conversation they have together.

## A comparison

| | Asker conforms | Responder conforms | Both conform |
|---|---|---|---|
| **Language owned by** | The responder | The asker | Both, together |
| **Who adapts** | The asker | The responder | Everyone |
| **Closest context map** | Open Host Service + Published Language | Anticorruption Layer, inverted Customer/Supplier | Shared Kernel / co-owned Published Language |
| **Where translation cost sits** | Amortized on the responder | Per asker, on the responder | On the collective, through governance |
| **Responder set** | Open | Known, often directed | A known group |
| **Cultural signal** | Transparent publication | Pragmatic, then bureaucratic if left | Collaborative, needs trust |
| **Good as** | A destination | An on-ramp | A shared foundation |

The context-map row is a translation, not a definition. A mode and a DDD
context-mapping pattern are different languages for the same thing.

## Separate Ways

There is a fourth outcome, and it is not a failure: nobody answers.

If no responder speaks your language, or none is willing to, the query goes
unanswered. In a synchronous call that would be a broken integration. Here it is
a finding. The seam held; nothing broke; you learned that the need is unmet or
the language is not shared.

Separate Ways is the graceful default. It is what lets a system withhold a
dependency until someone is genuinely ready to provide it, and it is the reason
an unanswered query can be more informative than a forced one.

## The maps

The same seam, drawn three ways.

Asker conforms:

```
            query (responder's published language)
   Asker ───────────────────────────────────────────▶ Responder
         ◀───────────────────────────────────────────
              response (published shape)
   The responder owns the capability and the published language.
```

Responder conforms:

```
            query (asker's Ubiquitous Language)
   Asker ───────────────────────────────────────────▶ Responder
         ◀───────────────────────────────────────────
              response (translated by an anticorruption layer)
   The responder adapts to each asker.
```

Both conform:

```
            query (shared, co-owned language)
   Asker ───────────────────────────────────────────▶ Responder
         ◀───────────────────────────────────────────
              response (shared shape)
   Both contexts keep the language meaningful together.
```

In practice a domain holds a mix: capabilities published as Open Host Services,
inside a language the domain shares.

```
   Domain: a co-owned published language
   ┌──────────────────────────────────────────────┐
   │   asker ──query──▶  [ Pricing ]       (OHS)   │
   │   asker ──query──▶  [ Inventory ]     (OHS)   │
   │   asker ──query──▶  [ Availability ]  (OHS)   │
   └──────────────────────────────────────────────┘
   Each capability speaks for itself; the domain shares
   the language its questions are asked in.
```

## Working together at scale

An organization is never all in one mode. Different sub-organizations, even
different teams, will sit in different places, and that is healthy. The goal is
not to move everyone to the same mode; it is to let the seam sit where it costs
least and to let it move when it should.

Efficiency comes from a few habits.

**Let the seam localize the cost.** In a world of direct point-to-point
integrations, every relationship can become its own negotiation. As a simple
illustration, that can grow quickly as participants multiply, while a shared
question catalog or a published language can reduce the number of distinct
agreements teams need to maintain. The actual numbers depend on the
architecture, but the direction matters: each move trades local adaptation for a
small amount of shared ownership.

**Publish where repetition justifies it.** A question asked in one place is a
query. A question asked in three places is a candidate for a catalog or a
published language. The seam itself tells you when: the third asker is the
signal.

**Give the language a curator.** A published language needs someone who owns its
meaning, its versions, and its boundaries. That can be a capability team, a
platform team, or a small group drawn from the contexts that share it. Without a
curator, a shared language drifts; with one, it stays alive.

**Let a platform team offer openness as a service.** A team that owns a
capability can offer it as an Open Host Service, with observable levels of
service rather than promises. Others ask; nobody depends on a particular server
staying up. This is how a shared language begins to pay for itself.

**Move deliberately, not all at once.** Because the query is the contract, a seam
can travel from responder-conforms to a shared catalog to a published language
without anyone rewriting an integration. The work is in the language and the
ownership, not in the wiring.

Contract count can be a useful illustration of progress. In some architectures,
direct point-to-point integrations approach an N×N pattern. A shared catalog can
bring that closer to N, and a published language can bring it closer to one per
capability. The actual shape depends on the architecture, but the direction is
the same: fewer bespoke agreements, and looser coupling, one seam at a time.

## Generative organizations

None of this is only a matter of architecture. The properties of Query/Response —
publish openly, ask without guaranteeing an answer, keep the asker sovereign,
treat silence as information — are also a set of cultural expectations, and they
point in one direction.

Ron Westrum described three kinds of organization: pathological, where
information is hoarded and messengers are blamed; bureaucratic, where information
is defended by departments and rules; and generative, where information flows,
messengers are safe, and failure invites inquiry. The pattern rewards the
generative one. It asks people to publish what they can answer, to ask without a
guarantee, and to treat an unmet need as a finding rather than a fault. An
organization that does those things gets more from the pattern — and the pattern,
used honestly, makes those things easier to do.

*Accelerate* found that loosely coupled architecture and a generative culture are
both strong predictors of delivery performance, and that they tend to reinforce
each other. Query/Response is a small, teachable way to build that coupling into
a system from the start: each seam that settles into a published language is one
fewer coordination meeting, one fewer dependency on a particular team's schedule,
one more part of the system that can change on its own.

There is a test worth applying to any published language, and it is a cultural
one. Is it open — can others see it, propose to it, and rely on it being versioned
with care? Or is it gatekept — a spec you must petition to use, changed on someone
else's schedule, with silence for questions? The first is generative, and it
compounds. The second is bureaucratic, and it also compounds, in the other
direction.

The self-renewing part is the point. A system built on movable seams can be
renewed a piece at a time, without a big-bang replacement, and an organization
that works this way renews its own boundaries as it learns. That is what makes
the practice regenerative rather than merely efficient.

## Anti-patterns

A few ways this goes wrong, all of them common.

- **Asker dialect sprawl.** Every asker in its own language, every responder
  translating forever. Keep responder-conforms a stage, not a home.
- **A gatekept published language.** A language that is technically open but
  practically closed — undocumented, rigidly versioned, changed on someone else's
  schedule. Publication without generosity is bureaucracy with extra steps.
- **Responders answering beyond their context.** A responder that guesses, or
  answers questions outside what it truly owns, teaches askers to trust things
  that are not true. Silence is better than a confident lie.
- **Query/Response as fire-and-forget RPC.** Using the pattern only to avoid a
  call, while still assuming one known responder, one answer, and no validation.
  That is a call with extra steps, and it keeps every dependency the call had.
- **Blaming silence.** Treating an unanswered query as someone's failure turns a
  finding into a fault and pushes the organization back toward the pathological.
  Silence is information; read it.

## The seam, in the end

The seam is where two contexts meet, and Query/Response keeps that meeting small.
The pattern does not remove the difference between contexts, and it does not
pretend to. It makes the difference visible — in the language of the query, and
in who conforms to whom — and it lets the difference move as the organization
learns.

That is the honest trade. Fewer guarantees, in exchange for a system, and an
organization, that can change one part at a time.
