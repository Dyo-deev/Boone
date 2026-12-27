import SwiftUI

struct ContentView: View {
    var body: some View {
        VStack(spacing: 16) {
            Image(systemName: "diamond.fill")
                .font(.system(size: 64))
                .foregroundStyle(.cyan)
            Text("Hello from a GitHub Mac")
                .font(.title2.bold())
            Text("Built by Boone Mac Build — no Mac needed.")
                .foregroundStyle(.secondary)
        }
        .padding()
    }
}
