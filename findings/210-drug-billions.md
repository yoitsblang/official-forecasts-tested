# The federal Medicaid drug file shows $190 billion too much, and we found out how to put it back

**In plain words.** The government has a [public file](https://data.medicaid.gov/dataset/0a2ec693-b322-54fb-a950-dfcdc873e3cf) of every drug that Medicaid pays for, by state and by quarter, back to 1991. Researchers use it to see what drugs cost and how many people take them. If you add up what the states paid directly for 2006, you get $148 billion. The real number is about $23 billion.

The extra comes from about 21,400 damaged lines, nearly all from three states: Washington, South Dakota and Tennessee. Going by the file, Washington's Medicaid paid for 5.1 billion prescriptions in three months. That's about 800 for every person in the state. South Dakota comes out at about 3,400 a person.

No money is missing. Nobody was paid this. The lines were cut in the wrong place, and because the cut is the same everywhere, you can undo it.

![Dollars in the Medicaid drug file by year, 2002 to 2008: as shown and after repair, with the government's own totals for 2004, 2006 and 2007](img/drug-billions.png)

**What happened to the lines.** Two numbers that sit next to each other, prescriptions and dollars, were split three digits too early. Take one drug in Washington, a box of Strattera in the summer of 2006:

| | prescriptions | dollars |
|---|---|---|
| in the file | 240,000 | 46,500,000.66 |
| really | 465 | about 66,000 |

The 465 is still there, it just landed at the front of the dollars. The 66 at the end is the real dollars in thousands. (The 24 in front is two stray digits. We don't know where they come from.) With 465 prescriptions you get 47 capsules each at $3 a capsule, which is normal. With 240,000 you'd get a tenth of a capsule each.

**How well the repair works**
- The file has the number of pills too, and that column isn't damaged. Pills times the usual price gives you what a line should cost. Of the repaired lines over $20,000, 91 of 100 come within a fifth of that. Before the repair it's 1 in 500.
- The repaired years fit the government's own books, which come from a different source (the claims themselves):

| year | in the file | repaired | government's total |
|---|---|---|---|
| 2004 | $60.9 billion | $40.1 billion | [$40.3 billion](https://www.cms.gov/files/document/2004allbenesuspdf) |
| 2006 | $147.6 billion | $22.8 billion | [$21.1 billion](https://www.cms.gov/files/document/2006allbenesuspdf) |
| 2007 | $37.5 billion | $22.3 billion | [$21.4 billion](https://www.cms.gov/files/document/2007allbenesuspdf) |

- The 21,400 lines show $191 billion and 10.2 billion prescriptions. Really they stand for about $0.46 billion and 5.3 million.

**Where they are**
- Washington: third quarter of 2006, nearly every line. The quarter shows $85 billion; really it's about $88 million. A few more in late 2003.
- South Dakota: third quarter of 2007, nearly every line. $15 billion shown, about $12 million real.
- Tennessee: 12 quarters from late 2000 to the end of 2006, a small part of the lines each time, but it adds up to about $89 billion too much. A handful of single lines in other quarters too.
- The file's own lines for the whole country carry the same mistake: $90.7 billion for the third quarter of 2006 alone.

**If you use the file.** You don't have to throw those years out. In the quarters listed in our [numbers](../results/drugbillions_count.json), for a line with 10,000 or more prescriptions that ends in four digits under 100:
- prescriptions = the last four digits × 1,000, plus the dollars divided by 100,000 (drop the rest)
- dollars = the last five digits before the point and the cents, as one number, × 1,000 (you lose anything under $1,000)

**What's already known.** Researchers have seen that something's off. A [2016 study](https://www.ajmc.com/view/medicaid-managed-care-penetration-and-drug-utilization-for-patients-with-serious-mental-illness) left out Washington 2006, South Dakota 2007 and Tennessee 2003 to 2007 because the spending was so high. It doesn't say what was wrong with them. We searched for an explanation or a repair and didn't find one. There may be one.

**What this doesn't say**
- Not that money was lost, stolen or paid twice. It's a fault in a table.
- Not who caused it, a state or the federal office. We can't see that from here.
- The repaired numbers are ours, not official, and good to about $1,000 a line.
- The file has other problems too. We wrote about [states' numbers in the wrong place](208-drug-quarters.md) before, and there are more odd quarters we haven't explained.

Data: the file as downloaded December 31, 2026 (last changed April 3, 2026), only what states paid directly, not through health plans. We looked at all years from 1991 to 2026; the health plans' lines don't have this. We found it because it ruined another count of ours. Of our guesses, we got the size right and one wrong: we thought the numbers would sit near a million, the end of a field, and they don't. A second program, written without knowing our answer, found the same cut and the same totals (21,408 lines against our 21,384). Code: [drugbillions.py](../code/augur/drugbillions.py), rules: [drugbillions.md](../plans/drugbillions.md).
