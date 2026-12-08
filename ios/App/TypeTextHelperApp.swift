import SwiftUI
import UIKit

@main
struct TypeTextHelperApp: App {
    var body: some Scene { WindowGroup { DraftView() } }
}

struct DraftView: View {
    @State private var draft = ""
    @State private var message = "文稿只保留在当前页面；退出前请自行保存原文。"

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 18) {
                    Text("先准备文稿，再切换到逐字输入键盘。")
                        .font(.headline)
                    TextEditor(text: $draft)
                        .frame(minHeight: 220)
                        .padding(8)
                        .overlay(RoundedRectangle(cornerRadius: 12).stroke(.secondary))
                        .accessibilityLabel("待输入文稿")
                    Button("复制文稿，供键盘导入") {
                        guard !draft.isEmpty else { message = "请先填入文字。"; return }
                        UIPasteboard.general.string = draft
                        message = "已复制。到目标输入框切换本键盘，再点“导入文稿”。"
                    }
                    .buttonStyle(.borderedProminent)
                    Text(message).font(.footnote).foregroundStyle(.secondary)
                    Group {
                        Text("设置与使用").font(.headline)
                        Text("1. 在 iPhone 设置中添加“逐字输入”键盘。")
                        Text("2. 从剪贴板导入需在键盘设置中手动开启“允许完全访问”。本原型不包含网络请求，不上传文稿。")
                        Text("3. 在目标输入框长按地球键，切换到逐字输入。")
                        Text("4. 点“导入文稿”，选择单行或多行，再点“开始”。")
                        Text("5. 点“暂停”可保留进度；继续前把光标放回输入末尾。")
                    }
                    .font(.subheadline)
                    Text("iPhone 原型，未完成真机验证。部分 App 不接受第三方键盘；密码框等位置会使用系统键盘。多行模式只用于真正的多行编辑器，某些应用可能把换行解释为发送。")
                        .font(.footnote).foregroundStyle(.secondary)
                }
                .padding()
            }
            .navigationTitle("逐字输入 · iPhone 原型")
        }
    }
}
