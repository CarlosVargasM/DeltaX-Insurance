import SwiftUI
@main struct TranslatorApp: App {
    var body: some Scene { WindowGroup { TranslatorView() } }
}
struct TranslatorView: View {
    @State private var english = false
    @State private var welcome = true
    @State private var mode = 0
    @State private var target = "English"
    let cream = Color(red: 248/255, green: 248/255, blue: 238/255)
    let forest = Color(red: 49/255, green: 88/255, blue: 59/255)
    let ink = Color(red: 37/255, green: 57/255, blue: 44/255)
    var body: some View {
        ScrollView {
            VStack(spacing: 24) {
                HStack {
                    Text("TRANSLATOR").tracking(2)
                    Spacer()
                    Button("ES") { english = false }.buttonStyle(.borderedProminent).tint(english ? .gray : forest)
                    Button("EN") { english = true }.buttonStyle(.borderedProminent).tint(english ? forest : .gray)
                }
                Text("DeltaX").font(.system(size: 56, weight: .bold))
                Text("Agtech · Carbon Credits · Green Finance").font(.caption)
                if welcome {
                    Spacer(minLength: 36)
                    Text(english ? "SPEAK.\nCOMMUNICATE.\nCONNECT." : "HABLA.\nCOMUNICA.\nCONECTA.").font(.system(size: 36, design: .serif)).multilineTextAlignment(.center)
                    Text(english ? "Communicate without borders." : "Comunícate sin fronteras.").multilineTextAlignment(.center)
                    Spacer(minLength: 36)
                    action(english ? "Begin" : "Comenzar") { welcome = false }
                } else {
                    ForEach(0..<3) { index in
                        Button { mode = index } label: {
                            HStack {
                                Image(systemName: ["mic","bubble.left.and.bubble.right","video"][index])
                                Text((english ? ["Speech","Conversation","Meeting"] : ["Discurso","Conversación","Reunión"])[index])
                                Spacer()
                                if mode == index { Image(systemName: "checkmark.circle.fill") }
                            }.padding(16).foregroundStyle(.white).background(forest).clipShape(RoundedRectangle(cornerRadius: 14))
                        }.buttonStyle(.plain)
                    }
                    Picker(english ? "Language" : "Idioma", selection: $target) {
                        ForEach(["English","Español","Kreyòl","Quechua","Náhuat"],id: \.self) { Text($0) }
                    }
                    Text(english ? "Local engine integration pending" : "Integración del motor local pendiente").font(.caption)
                    action(english ? "Back" : "Volver") { welcome = true }
                }
            }.padding(24).frame(maxWidth: 440).foregroundStyle(ink).frame(maxWidth: .infinity)
        }.background(cream.ignoresSafeArea())
    }
    func action(_ title: String, perform: @escaping () -> Void) -> some View {
        Button(action: perform) { Text(title).font(.headline).frame(maxWidth: .infinity).padding(16).foregroundStyle(.white).background(forest).clipShape(RoundedRectangle(cornerRadius: 14)) }.buttonStyle(.plain)
    }
}
