import SwiftUI
import UIKit

/// Einstellungen des Ereignismelders: eine Mitteilung, wenn eine Katze an den Napf kommt
struct MitteilungenAnsicht: View {
    @Environment(\.dismiss) private var schliessen
    @Environment(\.openURL) private var oeffnen
    @AppStorage(MeldeEinstellungen.schluesselAn) private var an = true
    @AppStorage(MeldeEinstellungen.schluesselUnbekannte) private var unbekannte = true
    @AppStorage(MeldeEinstellungen.schluesselPause) private var pause = 0
    @State private var erlaubt = true

    var body: some View {
        NavigationStack {
            Form {
                Section {
                    Toggle("Besuche melden", isOn: $an)
                    if an {
                        Toggle("Auch unbekannte Chips", isOn: $unbekannte)
                        Picker("Erneut melden", selection: $pause) {
                            ForEach(MeldeEinstellungen.pausen, id: \.self) { minuten in
                                Text(MeldeEinstellungen.pauseText(minuten)).tag(minuten)
                            }
                        }
                    }
                } footer: {
                    Text("Eine Mitteilung, sobald eine Katze an den Napf kommt, auch wenn die App im Hintergrund läuft. "
                         + "Das iPhone muss dafür in Bluetooth-Reichweite der Station sein. Besuche ohne Verbindung "
                         + "meldet die App gesammelt, sobald sie wieder verbunden ist. Pause: so lange war die Katze "
                         + "nicht am Napf. Einzelne Katzen lassen sich unter Katzen abschalten.")
                }
                if an && !erlaubt {
                    Section {
                        Text("Mitteilungen sind in den iOS-Einstellungen für ChipRead ausgeschaltet.")
                        Button("iOS-Einstellungen öffnen") {
                            if let url = URL(string: UIApplication.openSettingsURLString) { oeffnen(url) }
                        }
                    }
                }
            }
            .navigationTitle("Mitteilungen")
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) { Button("Fertig") { schliessen() } }
            }
            .task { erlaubt = await Mitteilungen.erlaubt() }
            .onChange(of: an) { _, neu in
                if neu { Task { erlaubt = await Mitteilungen.erlaubnisAnfragen() } }
            }
        }
    }
}
