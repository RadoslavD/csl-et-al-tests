import de.undercouch.citeproc.*;
import de.undercouch.citeproc.csl.*;
import java.nio.file.*;

public class Check {
    public static void main(String[] args) {
        // Same three family names as data/refs.json, using the native builder.
        var item = new CSLItemDataBuilder().id("abc").type(CSLType.BOOK).author(
            new CSLNameBuilder().family("Smith").build(),
            new CSLNameBuilder().family("Jones").build(),
            new CSLNameBuilder().family("Brown").build()).build();
        for (String file : args) {
            try {
                var processor = new CSL(new ListItemDataProvider(item), Files.readString(Path.of(file)));
                processor.setOutputFormat("text");
                var cite = processor.makeCitation("abc").get(0).getText().trim();
                var bib = processor.makeBibliography().getEntries()[0].trim();
                System.out.println(cite + "\t" + bib + "\t");
            } catch (Exception ex) {
                System.out.println("\t\t" + ex.toString().replaceAll("\\s+", " "));
            }
        }
    }
}
