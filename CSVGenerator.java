import java.io.FileWriter;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Paths;

public class CSVGenerator {

    // Method to generate a CSV file with project details
    public static void generateCSV(String fileName) {
        try (FileWriter writer = new FileWriter(fileName)) {
            // Writing CSV data
            writer.write("Project Gio,   Jack Henry\n");
            writer.write("Project Ryan,  Jack Henry\n");
            writer.write("Project Josh,  Jack Henry\n");

            System.out.println("CSV file generated successfully.");
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    // Method to print the contents of the CSV file
    public static void printCSV(String fileName) {
        try {
            Files.lines(Paths.get(fileName)).forEach(System.out::println);
        } catch (IOException e) {
            e.printStackTrace();
        }
    }

    public static void main(String[] args) {
        String fileName = "projects.csv";

        // Generate the CSV file
        generateCSV(fileName);

        // Print the CSV file content
        printCSV(fileName);
    }
}