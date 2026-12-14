# Query/Response

Query/Response is an asynchronous messaging pattern for expressing information
needs without creating dependencies on who provides the information. It enables
software systems to publish what they need and allows any capable participant to
respond, without requiring askers and responders to know about or depend on
each other.

## The problem

Software systems are built by organizations, and tend to reflect the
structures, responsibilities and boundaries of those organizations. Over time,
these boundaries become more than lines on an organizational chart: they turn
into architectural dependencies.

When a team needs information, it often has to know which other team owns it,
which service provides it, and how to establish and maintain a direct
integration with that service. What should be a straightforward expression of an
information need becomes a negotiation between organizational units.

This creates dependencies that extend far beyond the technical interface. Teams
become coupled to the availability, priorities, release schedules and internal
decisions of other teams. A change in ownership, a reorganization, or a shift in
priorities can suddenly become a software integration problem.

The consequences accumulate. Organizations spend time coordinating integrations
instead of developing capabilities. Teams duplicate information and
functionality to avoid dependencies. Services become tied to specific providers,
even when other parts of the organization could fulfill the same need.
Architectural boundaries begin to mirror organizational boundaries, making the
resulting systems increasingly difficult to evolve independently.

The underlying problem is not the existence of ownership or responsibility.
Organizations need both. It is the assumption that knowing who is responsible
for something must also determine who a software system communicates with.

**When software depends on knowing who provides information, every
organizational change risks becoming an architectural change.**

## The cost of direct dependencies

A direct integration establishes a relationship between two specific
participants. The consumer must know where to go, what to expect, and often how
the provider behaves. The provider, in turn, becomes part of the consumer's
operational and architectural assumptions.

As systems grow, these relationships multiply. Changes in ownership,
availability, priorities or capabilities ripple across integration boundaries.
Even when the technical contract remains unchanged, the organizational agreement
behind it may not.

Asynchronous messaging can help separate the lifecycles of communicating
systems, but it does not, by itself, remove their dependencies. A message sent
to a specific provider is still a dependency on that provider.

The deeper question is not whether communication is synchronous or asynchronous.
It is whether a system needs to know who provides the information it requires.

## A different way

Query/Response offers a different approach: build around what you need, not who
provides it.

**Ask, don't call.**

A participant that needs something publishes a query — a small, explicit
expression of that need — that names an address for responses. Any participant
able to answer may respond to that address. The asker need not know who
answered, or whether anyone will.

That is the whole idea. Everything else follows from taking it seriously.

## An inversion

Query/Response inverts the responsibility.

The asker states a need, chooses how long to wait, and decides what to do when
nothing arrives. The responder decides whether to answer, when, and how. Neither
owns the other. Two addresses — where queries are published, and where the asker
has asked for answers — are the only coordination points they share.

There is no acknowledgment. No guaranteed delivery. No promise of an answer.
These are not gaps waiting to be patched; they are the design. They move the
hard questions — timeouts, fallbacks, duplicates, trust — out into the open, at
design time, instead of hiding them behind a call that usually works.

## A pattern, not a platform

Query/Response is not a framework, a library, or a product. It is a way of
thinking about how parts of a system exchange information.

The pattern names the roles (publisher, consumer), the messages (query,
response), and the addresses that keep them apart. The asker acts as a query
publisher and response consumer; the responder acts as a query consumer and
response publisher. How those are carried — a broker, a log, a queue, something
else entirely — is an implementation decision. It belongs to the implementation,
not to the pattern.

Who decides what a query *means* is a different question, and the pattern leaves
it to the contexts involved. Agreeing on the language — whose terms a query is
written in, and who bears the cost of translation — is a matter of context
mapping. It is taken up in [The seam](the-seam.md).

## It starts with a question

A query is best expressed as a question in the language of the domain. This is
where Domain-Driven Design enters. A Bounded Context defines the boundary within
which a model, and its language, is consistent. Deciding which questions belong
in that context is a modeling act, not a technical one.

When needs are expressed in the Ubiquitous Language of their context, the
architecture becomes legible to the people who work in that context — domain
experts and developers alike. Queries stop being endpoint names and start being
statements about what the system knows.

## Finding the questions

Event Storming puts the events and commands of a domain on a wall and asks the
people who live in it to explain how it works. In between the events, questions
appear: what did we not know, who would have known it, and what would we have
done with the answer?

Query/Response makes those questions first-class artifacts. During discovery, a
query that nobody answers is a finding, not a failure.

## Who answers

A response capability needs a clear owner. *Team Topologies* asks us to draw
boundaries around the capabilities a team can genuinely own, including the
cognitive load of owning them.

When a team owns a response capability, it owns the meaning and shape of the
queries it accepts and the answers it returns. It publishes that contract so
others can rely on it. The addresses used to publish queries and receive
responses are implementation-level coordination points that make the contract
usable, not the ownership boundary itself. Other teams may ask; nobody is forced
to depend on a particular responder being available. Platform teams can offer
response capabilities as a service, with observable levels of service rather
than promises.

Where these capabilities meet, someone has to own the language of the questions
too. That negotiation — who conforms to whom, and where the work of translation
happens — is a context-mapping decision. [The seam](the-seam.md) lays out the
modes it can take, and what each asks of an organization.

## Why it matters

The research behind *Accelerate* found that loosely coupled architecture and
team autonomy are strong predictors of continuous delivery performance: teams
that can deploy independently, without coordinating with others, tend to ship
faster and recover from failure sooner.

Query/Response offers one concrete way to design for that kind of loose
coupling by expressing needs without binding askers to specific providers. The
research supports the value of that architectural direction; it does not, by
itself, establish that Query/Response produces those outcomes.

## What it asks of you

- Decide how long you are willing to wait.
- Decide what to show when nobody answers.
- Expect duplicates, and expect contradictions.
- Validate everything you receive.
- Design for the fact that you do not control who responds, or what they send.

The pattern deliberately offers few guarantees. In return, it gives you a system
that can change one part at a time.

## An invitation

This is a pattern, a practice, and a way of talking about design. It is being
written down slowly, in public, alongside the talks, workshops, and
implementations that put it to work.

Take what is useful. Question the rest. Then ask a better question.
