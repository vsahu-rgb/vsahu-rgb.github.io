---
layout: archive
title: "Sitemap"
permalink: /sitemap/
author_profile: true
---

{% include base_path %}

A list of everything on the site. There is also an [XML version]({{ base_path }}/sitemap.xml) for robots.

<h2>Pages</h2>
{% include archive-pages.html %}

<h2>Publications</h2>
<ul>
{% assign papers = site.data.publications.items | sort: "date" | reverse %}
{% for item in papers %}
  <li><a href="{{ item.url }}">{{ item.title }}</a>, {{ item.year }}</li>
{% endfor %}
</ul>

<h2>Software</h2>
<ul>
{% assign software = site.data.software.items | sort: "date" | reverse %}
{% for item in software %}
  <li><a href="{{ item.url }}">{{ item.title }}</a>, {{ item.year }}</li>
{% endfor %}
</ul>
