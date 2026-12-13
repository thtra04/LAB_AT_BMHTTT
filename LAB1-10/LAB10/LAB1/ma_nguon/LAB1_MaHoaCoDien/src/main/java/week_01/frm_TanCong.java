package week_01;

import java.awt.Dimension;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;

/** Bài nâng cao 02: ba kỹ thuật phân tích (tấn công) mật mã cổ điển. */
public class frm_TanCong extends JFrame {

    private final JTextArea txt_cipher = new JTextArea(2, 40);
    private final JButton btn_bruteforce = new JButton("Brute Force Caesar");
    private final JButton btn_frequency = new JButton("Frequency Analysis");
    private final JTextField txt_known_plain = new JTextField("HELLO", 12);
    private final JTextField txt_known_cipher = new JTextField("RIJVS", 12);
    private final JButton btn_known = new JButton("Known Plaintext (Vigenere)");
    private final JTextArea txt_result = new JTextArea(14, 44);
    private final JLabel lbl_status = new JLabel("Sẵn sàng.");

    public frm_TanCong() {
        setTitle("Phân tích mật mã cổ điển");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        txt_cipher.setLineWrap(true);
        txt_cipher.setWrapStyleWord(true);
        txt_result.setEditable(false);
        txt_result.setFont(new Font("Monospaced", Font.PLAIN, 13));
        buildUI();
        wire();
        pack();
        setLocationRelativeTo(null);
    }

    private void buildUI() {
        JPanel root = new JPanel(new GridBagLayout());
        root.setBorder(BorderFactory.createEmptyBorder(14, 16, 14, 16));
        GridBagConstraints g = new GridBagConstraints();
        g.insets = new Insets(5, 5, 5, 5);
        g.anchor = GridBagConstraints.WEST;
        g.fill = GridBagConstraints.HORIZONTAL;
        int row = 0;

        JLabel title = new JLabel("PHÂN TÍCH (TẤN CÔNG) MẬT MÃ CỔ ĐIỂN");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1; root.add(title, g);
        row++;

        g.gridwidth = 1; g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Ciphertext:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        JScrollPane spc = new JScrollPane(txt_cipher);
        spc.setPreferredSize(new Dimension(500, 50));
        root.add(spc, g);
        row++;

        JPanel topBtns = new JPanel();
        topBtns.add(btn_bruteforce);
        topBtns.add(btn_frequency);
        g.gridx = 1; g.gridy = row; g.weightx = 1; g.fill = GridBagConstraints.NONE;
        root.add(topBtns, g);
        row++;

        g.fill = GridBagConstraints.HORIZONTAL; g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Bản rõ đã biết:"), g);
        JPanel knownPanel = new JPanel(new GridBagLayout());
        GridBagConstraints kg = new GridBagConstraints();
        kg.insets = new Insets(0, 0, 0, 10);
        kg.gridx = 0; knownPanel.add(txt_known_plain, kg);
        kg.gridx = 1; knownPanel.add(new JLabel("Bản mã:"), kg);
        kg.gridx = 2; knownPanel.add(txt_known_cipher, kg);
        g.gridx = 1; g.gridy = row; g.weightx = 1; root.add(knownPanel, g);
        row++;

        JPanel knownBtn = new JPanel();
        knownBtn.add(btn_known);
        g.gridx = 1; g.gridy = row; g.fill = GridBagConstraints.NONE; root.add(knownBtn, g);
        row++;

        g.fill = GridBagConstraints.HORIZONTAL; g.weightx = 0; g.anchor = GridBagConstraints.NORTHWEST;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Kết quả:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1; g.weighty = 1; g.fill = GridBagConstraints.BOTH;
        JScrollPane spr = new JScrollPane(txt_result);
        spr.setPreferredSize(new Dimension(500, 260));
        root.add(spr, g);
        row++;

        g.weighty = 0; g.fill = GridBagConstraints.HORIZONTAL; g.anchor = GridBagConstraints.WEST;
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        root.add(lbl_status, g);

        setContentPane(root);
    }

    private void wire() {
        btn_bruteforce.addActionListener(e -> {
            String cipher = txt_cipher.getText().trim();
            if (cipher.isEmpty()) {
                JOptionPane.showMessageDialog(this, "Hãy nhập Ciphertext.");
                return;
            }
            txt_result.setText(AttackDemos.caesarBruteForce(cipher));
            txt_result.setCaretPosition(0);
            lbl_status.setText("Đã thử đủ 26 khóa Caesar.");
        });
        btn_frequency.addActionListener(e -> {
            String cipher = txt_cipher.getText().trim();
            if (cipher.isEmpty()) {
                JOptionPane.showMessageDialog(this, "Hãy nhập Ciphertext.");
                return;
            }
            txt_result.setText(AttackDemos.frequency(cipher));
            txt_result.setCaretPosition(0);
            lbl_status.setText("Đã thống kê tần suất chữ cái.");
        });
        btn_known.addActionListener(e -> {
            try {
                String key = AttackDemos.knownPlaintext(txt_known_plain.getText(), txt_known_cipher.getText());
                txt_result.setText("Khóa Vigenère suy ra từng vị trí: " + key
                        + "\nNếu khóa ngắn hơn bản rõ, khóa sẽ lặp lại (KEY KEY ...).");
                lbl_status.setText("Khóa suy ra: " + key);
            } catch (IllegalArgumentException ex) {
                JOptionPane.showMessageDialog(this, ex.getMessage(), "Dữ liệu không hợp lệ", JOptionPane.ERROR_MESSAGE);
            }
        });
    }
}
