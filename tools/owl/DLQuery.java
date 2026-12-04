import java.io.BufferedReader;
import java.io.File;
import java.io.FileReader;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import java.util.stream.Collectors;
import org.semanticweb.HermiT.ReasonerFactory;
import org.semanticweb.owlapi.apibinding.OWLManager;
import org.semanticweb.owlapi.expression.ShortFormEntityChecker;
import org.semanticweb.owlapi.model.OWLClassExpression;
import org.semanticweb.owlapi.model.OWLOntology;
import org.semanticweb.owlapi.model.OWLOntologyManager;
import org.semanticweb.owlapi.reasoner.InferenceType;
import org.semanticweb.owlapi.reasoner.OWLReasoner;
import org.semanticweb.owlapi.util.BidirectionalShortFormProviderAdapter;
import org.semanticweb.owlapi.util.DLExpressivityChecker;
import org.semanticweb.owlapi.util.SimpleShortFormProvider;
import org.semanticweb.owlapi.util.mansyntax.ManchesterOWLSyntaxParser;

/**
 * Runs Protégé-style DL queries with HermiT.
 *
 * Usage: java DLQuery ONTOLOGY QUERIES_TSV
 * Each input line is "id<TAB>Manchester class expression". Each output line is
 * "id<TAB>satisfiable<TAB>equivalent classes<TAB>concrete subclasses<TAB>all named subclasses",
 * names separated by ";".
 * Concrete subclasses are the named subclasses (Direct unticked in Protégé) that have no named
 * subclasses of their own, i.e. dishes rather than families or diet classes; owl:Nothing is
 * omitted.
 *
 * The first output line is "#timing<TAB>load ms<TAB>first classification ms<TAB>median
 * classification ms<TAB>runs<TAB>all queries ms". Classification (consistency check plus class
 * hierarchy, what Protégé's "Start reasoner" does) is repeated with fresh HermiT instances because
 * the first run in a JVM includes warm-up. The second line is "#metrics<TAB>classes<TAB>logical
 * axioms<TAB>individuals<TAB>object properties<TAB>DL expressivity<TAB>defined classes".
 */
public class DLQuery {
    public static void main(String[] args) throws Exception {
        if (args.length != 2) {
            System.err.println("usage: DLQuery ONTOLOGY QUERIES_TSV");
            System.exit(2);
        }
        long start = System.nanoTime();
        OWLOntologyManager manager = OWLManager.createOWLOntologyManager();
        OWLOntology ontology = manager.loadOntologyFromOntologyDocument(new File(args[0]));
        double loadMs = millisSince(start);

        final int runs = 10;
        List<Double> classifyMs = new ArrayList<>();
        OWLReasoner reasoner = null;
        for (int run = 0; run < runs; run++) {
            if (reasoner != null) {
                reasoner.dispose();
            }
            start = System.nanoTime();
            reasoner = new ReasonerFactory().createReasoner(ontology);
            reasoner.precomputeInferences(InferenceType.CLASS_HIERARCHY);
            classifyMs.add(millisSince(start));
        }
        double firstMs = classifyMs.get(0);
        Collections.sort(classifyMs);
        double medianMs = (classifyMs.get(runs / 2 - 1) + classifyMs.get(runs / 2)) / 2;
        final OWLReasoner hermit = reasoner;
        if (!hermit.isConsistent()) {
            System.err.println("ontology is inconsistent");
            System.exit(1);
        }
        SimpleShortFormProvider names = new SimpleShortFormProvider();
        ShortFormEntityChecker checker = new ShortFormEntityChecker(
                new BidirectionalShortFormProviderAdapter(manager, ontology.getImportsClosure(), names));
        String defined = ontology.getClassesInSignature().stream()
                .filter(c -> !ontology.getEquivalentClassesAxioms(c).isEmpty())
                .map(names::getShortForm).sorted().collect(Collectors.joining(";"));
        String metrics = String.join("\t", "#metrics",
                String.valueOf(ontology.getClassesInSignature().size()),
                String.valueOf(ontology.getLogicalAxiomCount()),
                String.valueOf(ontology.getIndividualsInSignature().size()),
                String.valueOf(ontology.getObjectPropertiesInSignature().size()),
                new DLExpressivityChecker(ontology.getImportsClosure()).getDescriptionLogicName(),
                defined);
        StringBuilder answers = new StringBuilder();
        start = System.nanoTime();
        try (BufferedReader in = new BufferedReader(new FileReader(args[1]))) {
            String line;
            while ((line = in.readLine()) != null) {
                if (line.isBlank() || line.startsWith("#")) {
                    continue;
                }
                String[] fields = line.split("\t", 2);
                ManchesterOWLSyntaxParser parser = OWLManager.createManchesterParser();
                parser.setDefaultOntology(ontology);
                parser.setOWLEntityChecker(checker);
                parser.setStringToParse(fields[1]);
                OWLClassExpression query = parser.parseClassExpression();
                String equivalent = hermit.getEquivalentClasses(query).getEntities().stream()
                        .map(names::getShortForm).sorted().collect(Collectors.joining(";"));
                String allSubclasses = hermit.getSubClasses(query, false).getFlattened().stream()
                        .filter(c -> !c.isOWLNothing())
                        .map(names::getShortForm).sorted().collect(Collectors.joining(";"));
                String subclasses = hermit.getSubClasses(query, false).getFlattened().stream()
                        .filter(c -> !c.isOWLNothing())
                        .filter(c -> hermit.getSubClasses(c, true).isBottomSingleton())
                        .map(names::getShortForm).sorted().collect(Collectors.joining(";"));
                answers.append(fields[0]).append('\t').append(hermit.isSatisfiable(query))
                        .append('\t').append(equivalent).append('\t').append(subclasses)
                        .append('\t').append(allSubclasses).append('\n');
            }
        }
        double queriesMs = millisSince(start);
        System.out.printf(java.util.Locale.ROOT, "#timing\t%.1f\t%.1f\t%.1f\t%d\t%.1f%n",
                loadMs, firstMs, medianMs, runs, queriesMs);
        System.out.println(metrics);
        System.out.print(answers);
    }

    private static double millisSince(long start) {
        return (System.nanoTime() - start) / 1_000_000.0;
    }
}
