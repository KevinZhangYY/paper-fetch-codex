// Zotero Desktop Run JavaScript, async mode. Dry run unless apply is explicitly true.
async function fillSpringerMetadata(key, version, metadataPath, apply = false) {
  const m = JSON.parse(await Zotero.File.getContentsAsync(metadataPath));
  const clean = v => typeof v === 'string' ? v.trim() : '';
  const norm = v => clean(v).replace(/^https?:\/\/(?:dx\.)?doi\.org\//i, '').toLowerCase();
  if (!norm(m.doi) || !clean(m.title)) throw Error('Missing source identity');
  const page1 = clean(m.startingPage), page2 = clean(m.endingPage);
  const values = {title:m.title, publicationTitle:m.publicationName, date:m.publicationDate,
    volume:m.volume, issue:m.number, ISSN:m.issn || m.eIssn, language:m.language,
    abstractNote:m.abstract, pages:page1 && page2 ? (page1===page2 ? page1 : page1+'–'+page2) : ''};
  return await Zotero.DB.executeTransaction(async () => {
    const item = await Zotero.Items.getByLibraryAndKeyAsync(Zotero.Libraries.userLibraryID,key);
    if (!item || item.deleted || item.itemType !== 'journalArticle' || item.version !== version ||
        norm(item.getField('DOI')) !== norm(m.doi)) throw Error('Item identity or version changed');
    const changes = {};
    for (const [f,v] of Object.entries(values)) {
      if (item.getField(f) || !clean(v)) continue;
      changes[f] = clean(v);
    }
    if (apply && Object.keys(changes).length) {
      for (const [f,v] of Object.entries(changes)) item.setField(f,v);
      await item.save();
    }
    return {key,fields:Object.keys(changes),applied:apply && Object.keys(changes).length>0};
  });
}
