from common import retrieve
qs = ["Who are the members of Group 2 and what are their roles?",
      "What is Eventer and what problem does it solve?",
      "what is the name of the system?",
      "how to make adobo"]
for q in qs:
    hits = retrieve(q, k=3, max_distance=None)
    print(round(hits[0]["distance"], 2), q)