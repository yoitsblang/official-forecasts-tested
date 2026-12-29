# 98 of Connecticut's 169 towns haven't switched on the stop for fake mail sent in their name

*December 29, 2026. Counted by two separate programs, which agree. The state's office for town cyber security was asked about it the same day. We don't name the towns that are open.*

E-mail was built without a check on the sender. Anyone can write any address in the "From" line, also the tax office of a town. So there is a public setting, called DMARC, in which the owner of an address says what other mail systems should do with a fake: let it through, put it in the junk folder, or refuse it. It costs nothing to set, though it takes some care.

We looked it up for all 169 towns, using the address the state lists for each town's tax collector.

![What the 169 towns ask mail systems to do with a fake in their name](img/town-mail.png)

| What the town asks for | Towns |
|---|---|
| Nothing at all, no setting found | 58 |
| Only watch, let it through | 40 |
| Stop a part of the fakes | 7 |
| Put fakes in junk | 45 |
| Refuse fakes | 19 |

**So 98 towns, 58%, ask for nothing to be stopped.** 64 have it fully on. Stamford, Hartford and Waterbury are among them.

A town with a .gov address isn't much better off. 41 of the 93 with .gov are at least partly on, against 30 of the 76 others.

## Why it matters

A bill or a change of bank account that comes from the town's real address looks right even to a careful person. Federal offices [have had to switch this on](https://www.cisa.gov/news-events/directives/bod-18-01-enhance-email-and-web-security) since 2018. We found no such rule for towns.

## What it doesn't do

- **It doesn't stop look-alike addresses.** The fake permit bills that several Connecticut towns warned about in 2026 ([Burlington](https://burlingtonct.gov/CivicAlerts.asp?AID=167) for one) come from an address that only looks similar. This setting wouldn't have caught those.
- **It doesn't stop a mailbox that was broken into.** That is what happened in Plymouth in 2024, when a [supplier's hacked mail](https://www.nbcconnecticut.com/news/local/town-of-plymouth-unintentionally-sends-money-to-scammers/3373613/) cost the town $208,300.
- An open setting doesn't mean that anyone has misused it, or that a fake always gets through. Large mail services have filters of their own.
- "Watch only" can be the right first step. A town should look for a while at what is sent in its name before it blocks anything, or real mail gets lost.

## For a town that wants to check

Look up the TXT record at `_dmarc.` plus the town's mail address part after the @. If there is none, or if it says `p=none`, nothing is being stopped. The usual way is to start with `p=none`, read the reports for a few weeks, then go to `quarantine` and later to `reject`.

## How we did it

The addresses come from the state's [list of tax collectors](https://portal.ct.gov/-/media/OPM/IGPP/Municipal-Directories/Tax-Collector-List.pdf), or the [assessors' list](https://portal.ct.gov/-/media/OPM/IGPP/Municipal-Directories/Assessor-Directory.pdf) where the collector uses another provider. The setting is public, like an entry in a phone book. We sent no mail and touched no town's system. Two public look-up services gave the same answer each time.

Twelve towns use two different addresses. With the other one, 97 towns would be open instead of 98. One town's setting is broken by a typing slip. It wanted fakes put in junk, but gets nothing.

A few companies have counted this for schools and for .gov addresses across the country. This is only the list for Connecticut's towns.

We [wrote down three guesses](../plans/town-mail.md) first. At least a quarter with no setting: right, 34%. Fewer than half fully on: right, 38%. Towns with .gov fully on at least 1.3 times as often: just wrong, 1.27 times.

The counting code is `code/augur/townmail.py`. It prints totals only. The saved answers aren't in this project, because they would name the open towns.
