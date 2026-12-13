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

## The cost of a synchronous call

When one service calls another, it inherits the other's availability. When that
service calls a third, the first inherits the whole chain. Latency adds up.
Deployments can become entangled. A change in one place can require a
coordinated change somewhere else.

A call is a decision made on behalf of the future. It says that two things must
be reachable at the same moment, with a contract neither side can change alone.
That is fine while little changes. It stops being fine when change is the
normal state of a system.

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
owns the other. The address between them is the only coordination point they
share.

There is no acknowledgment. No guaranteed delivery. No promise of an answer.
These are not gaps waiting to be patched; they are the design. They move the
hard questions — timeouts, fallbacks, duplicates, trust — out into the open, at
design time, instead of hiding them behind a call that usually works.

## A pattern, not a platform

Query/Response is not a framework, a library, or a product. It is a way of
thinking about how parts of a system exchange information.

The pattern names the roles (publisher, consumer), the messages (query,
response), and the address that keeps them apart. The asker acts as a query
publisher and response consumer; the responder acts as a query consumer and
response publisher. How those are carried — a broker, a log, a queue, something
else entirely — is an implementation decision. It belongs to the implementation,
not to the pattern.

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

An address is a contract, and every contract has an owner. *Team Topologies*
asks us to draw boundaries around the capabilities a team can genuinely own,
including the cognitive load of owning them.

When a team owns a response capability, it owns an address and the shape of the
answers sent there. Other teams may ask; nobody is forced to depend on a
particular server staying up. Platform teams can offer response capabilities as
a service, with observable levels of service rather than promises.

## Why it matters

The research behind *Accelerate* found that loosely coupled architecture is a
strong predictor of continuous delivery performance: teams that can deploy
independently, without coordinating with others, ship faster and recover from
failure sooner.

Query/Response is a concrete, teachable way to build that kind of coupling into
a system from the beginning — not as an afterthought, but as the default shape
of every integration.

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
