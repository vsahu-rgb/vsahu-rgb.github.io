---
layout: archive
title: "CV"
description: "CV of Vihaan Sahu: education, research interests, skills, software, publications and peer review."
permalink: /cv/
author_profile: true
redirect_from:
  - /resume
---

Education
======
* MD, Georgian National University SEU, Tbilisi, Georgia

Research interests
======
* Evidence synthesis and meta-analysis in clinical medicine
* Risk-of-bias assessment and critical appraisal methodology
* Validation of large language models in systematic review workflows
* Open-source research software for evidence synthesis

Skills
======
* Evidence synthesis methodology: systematic reviews, meta-analyses, network meta-analysis
* Risk-of-bias, critical appraisal and certainty of evidence: ROBIS, NOS, JBI, MMAT, GRADE
* Large language model evaluation and integration in research workflows
* Research software development, from design to open-source release
* Data visualization for evidence synthesis

Software
======
<ul>
{% assign software = site.data.software.items | sort: "date" | reverse %}
{% for item in software %}
  <li>{{ item.title }}. <i>{{ item.label }}</i>{% if item.version %}, {{ item.version }}{% endif %}, {{ item.year }}{% if item.url %}. <a href="{{ item.url }}">DOI</a>{% endif %}</li>
{% endfor %}
</ul>

Publications
======
<ul>
{% assign papers = site.data.publications.items | sort: "date" | reverse %}
{% for item in papers %}
  <li>{{ item.citation }}</li>
{% endfor %}
</ul>

Peer review
======
<ul>
{% assign reviews = site.data.peer_reviews.items %}
{% for item in reviews %}
  <li>Reviewer for <i>{{ item.journal }}</i>{% if item.publisher %} ({{ item.publisher }}){% endif %}, {{ item.reviews }} review{% if item.reviews != 1 %}s{% endif %}{% if item.years.size > 0 %}, {{ item.years | join: " and " }}{% endif %} (ORCID)</li>
{% endfor %}
  <li>Separate record on <a href="{{ site.author.webofscience }}">Web of Science</a></li>
</ul>
