const CSL = require("citeproc");
const read = path => require("fs").readFileSync(path, "utf8");
const locale = read("data/en.xml");
for (const file of process.argv.slice(2)) {
  const item = JSON.parse(read("data/refs.json"))[0];
  try {
    const engine = new CSL.Engine({
      retrieveLocale: () => locale,
      retrieveItem: () => item
    }, read(file), "en-US");
    engine.setOutputFormat("text");
    engine.updateItems([item.id]);
    const citation = engine.makeCitationCluster([{id: item.id}]);
    const bibliography = engine.makeBibliography()[1][0].trim();
    console.log(JSON.stringify([citation, bibliography, ""]));
  } catch (error) {
    console.log(JSON.stringify(["", "", String(error)]));
  }
}
