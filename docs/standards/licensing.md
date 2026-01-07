# Engram Labs Licensing Rationale

*(Plain English)*

Engram is not a toy library or a convenience wrapper. It is infrastructure for constructing cognitive systems that can meaningfully affect people. That carries responsibility.

We are releasing the Engram framework under the GNU Affero General Public License v3 (AGPLv3) because we want three things to be true at the same time:

1. **The core framework should be open and inspectable**
   Anyone should be able to study how Engram works, audit its assumptions, and verify that safety and fiduciary constraints are not cosmetic. Trust requires visibility.

2. **Improvements should flow back to the commons**
   If you build on Engram, fix bugs, or extend its capabilities, those improvements should not disappear into private silos. AGPL ensures that meaningful derivatives remain available to the community that made them possible.

3. **Silent commercial extraction should not be free**
   Running Engram as a closed, proprietary service while benefiting from its open development undermines both the project and its safety goals. AGPL closes the “SaaS loophole” by requiring source disclosure even when software is accessed over a network.

This licence choice is intentional. It reflects our belief that cognitive infrastructure should not be stripped of safeguards, rebranded, and monetised without accountability.

At the same time, we recognise that some organisations need to use Engram in proprietary or regulated environments where open-sourcing their entire stack is not viable. For those cases, we offer a **commercial licence**.

The model is simple:

* **Open use remains open.**
* **Private profit requires a relationship.**

This keeps the project sustainable without compromising its principles.

---

## Commercial Licensing FAQ

*(Minimal, practical)*

**Do I need a commercial licence to use Engram?**
You need a commercial licence if you want to use Engram in a way that does not comply with AGPLv3. Most commonly, this means using it in a closed-source product or service.

**When is AGPL compliance enough?**
AGPL compliance is sufficient if:

* Your use of Engram is open source, and
* Users who interact with your Engram-powered system can access the full corresponding source code of that system.

**What if we run Engram as part of a paid SaaS product?**
If users interact with Engram over a network and you do not provide them with the complete corresponding source code, you need a commercial licence.

**What does a commercial licence give us?**
A commercial licence allows you to:

* Use Engram in proprietary or closed-source systems.
* Offer Engram-powered services without source disclosure.
* Integrate Engram into regulated or internal platforms where AGPL obligations are not acceptable.

Commercial licences also come with direct support and a clear line of accountability.

**Is the commercial licence mandatory for enterprises?**
No. Enterprises are free to comply with AGPLv3 if that works for them. The commercial licence exists for organisations that cannot or do not wish to do so.

**How do we get a commercial licence?**
Contact Engram Labs directly. We keep the process human and lightweight. No automated traps, no ambiguous terms.

---

## What “Network Use” Means for Engram Under AGPLv3

Under the AGPLv3, “network use” is not a grey area for this project.

In the context of Engram, **network use includes**:

* Running Engram on a server where users interact with it via:

  * Web interfaces
  * APIs
  * Chat endpoints
  * Embedded agent services
* Offering “Engram-as-a-Service”, managed personas, or hosted cognitive systems.
* Any situation where Engram processes user input remotely and returns output over a network.

If users can meaningfully interact with Engram without receiving the software itself, that interaction counts as network use.

**What this means in practice**:

* If you run Engram behind an API or web service, you must provide those users access to the complete corresponding source code of the Engram-based system, unless you hold a commercial licence.
* Simply not distributing binaries does not avoid this obligation.
* Modifying Engram, wrapping it, or embedding it inside a larger system does not change this requirement.

This clarity is deliberate. We want there to be no ambiguity about when obligations apply.
