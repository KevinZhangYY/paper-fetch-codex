// Zotero Desktop: Tools → Developer → Run JavaScript (async).
// Set manifestPath and collectionKey to the checked local manifest/collection.
async function attachVerified(manifestPath, collectionKey) {
 const library = Zotero.Libraries.userLibraryID;
 const collection = await Zotero.Collections.getByLibraryAndKeyAsync(library, collectionKey);
 if (!collection) throw Error("Collection not found");
 const records=JSON.parse(await Zotero.File.getContentsAsync(manifestPath)), results=[];
 for (const r of records) {
  try {
   const parent=await Zotero.Items.getByLibraryAndKeyAsync(library,r.key);
   if (!parent || parent.deleted || !parent.inCollection(collection.id) || parent.getField('DOI').trim().toLowerCase()!==r.doi.toLowerCase()) throw Error('Parent changed');
   const before=parent.getAttachments().map(id=>Zotero.Items.get(id).key).sort();
   if(JSON.stringify(before)!==JSON.stringify([...r.before].sort())) throw Error('Attachments changed');
   const bytes=await IOUtils.read(r.file);
   const hash=Array.from(new Uint8Array(await crypto.subtle.digest('SHA-256',bytes)),b=>b.toString(16).padStart(2,'0')).join('');
   if(hash!==r.sha) throw Error('Source hash changed');
   const child=await Zotero.Attachments.importFromFile({file:r.file,parentItemID:parent.id,contentType:'application/pdf',title:'全文 PDF'});
   results.push([r.key,child.key]);
  } catch(e){results.push([r.key,String(e)]);}
 }
 return results;
}
