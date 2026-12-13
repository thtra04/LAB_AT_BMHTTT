package week_01;

import java.awt.Dimension;
import java.awt.Font;
import java.awt.GridBagConstraints;
import java.awt.GridBagLayout;
import java.awt.Insets;
import javax.swing.BorderFactory;
import javax.swing.JButton;
import javax.swing.JComboBox;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.JOptionPane;
import javax.swing.JPanel;
import javax.swing.JScrollPane;
import javax.swing.JTextArea;
import javax.swing.JTextField;

/** Bài nâng cao 01: một form chọn 6 thuật toán + lưu lịch sử SQL Server. */
public class frm_TongHop extends JFrame {

    private final JComboBox<String> cbo_algorithm = new JComboBox<>(CipherTongHop.ALGORITHMS);
    private final JLabel lbl_hint = new JLabel("Khóa mẫu: 3");
    private final JTextArea txt_plaintext = new JTextArea(3, 44);
    private final JTextField txt_key = new JTextField("3", 18);
    private final JTextArea txt_ciphertext = new JTextArea(3, 44);
    private final JButton btn_encrypt = new JButton("Encrypt");
    private final JButton btn_decrypt = new JButton("Decrypt");
    private final JButton btn_open = new JButton("Open File");
    private final JButton btn_save = new JButton("Save File");
    private final JButton btn_sql = new JButton("Kết nối SQL Server");
    private final JButton btn_history = new JButton("Xem lịch sử");
    private final JLabel lbl_status = new JLabel("Sẵn sàng.");

    public frm_TongHop() {
        setTitle("Chương trình tổng hợp - 6 thuật toán");
        setDefaultCloseOperation(DISPOSE_ON_CLOSE);
        txt_plaintext.setLineWrap(true);
        txt_plaintext.setWrapStyleWord(true);
        txt_ciphertext.setLineWrap(true);
        txt_ciphertext.setWrapStyleWord(true);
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

        JLabel title = new JLabel("CHƯƠNG TRÌNH TỔNG HỢP 6 THUẬT TOÁN CỔ ĐIỂN");
        title.setFont(new Font("Segoe UI", Font.BOLD, 18));
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        root.add(title, g);
        row++;

        g.gridwidth = 1; g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Thuật toán:"), g);
        JPanel algoPanel = new JPanel(new GridBagLayout());
        GridBagConstraints ag = new GridBagConstraints();
        ag.insets = new Insets(0, 0, 0, 12);
        cbo_algorithm.setPreferredSize(new Dimension(200, 26));
        ag.gridx = 0; algoPanel.add(cbo_algorithm, ag);
        ag.gridx = 1; ag.weightx = 1; ag.fill = GridBagConstraints.HORIZONTAL; algoPanel.add(lbl_hint, ag);
        g.gridx = 1; g.gridy = row; g.weightx = 1; root.add(algoPanel, g);
        row++;

        g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Plaintext:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        JScrollPane sp1 = new JScrollPane(txt_plaintext);
        sp1.setPreferredSize(new Dimension(560, 70));
        root.add(sp1, g);
        row++;

        g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Key:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        txt_key.setPreferredSize(new Dimension(200, 28));
        JPanel keyWrap = new JPanel(new GridBagLayout());
        GridBagConstraints kg = new GridBagConstraints();
        kg.gridx = 0; kg.anchor = GridBagConstraints.WEST; keyWrap.add(txt_key, kg);
        kg.gridx = 1; kg.weightx = 1; kg.fill = GridBagConstraints.HORIZONTAL; keyWrap.add(new JLabel(), kg);
        root.add(keyWrap, g);
        row++;

        g.weightx = 0;
        g.gridx = 0; g.gridy = row; root.add(new JLabel("Ciphertext:"), g);
        g.gridx = 1; g.gridy = row; g.weightx = 1;
        JScrollPane sp2 = new JScrollPane(txt_ciphertext);
        sp2.setPreferredSize(new Dimension(560, 70));
        root.add(sp2, g);
        row++;

        JPanel buttons = new JPanel();
        buttons.add(btn_encrypt);
        buttons.add(btn_decrypt);
        buttons.add(btn_open);
        buttons.add(btn_save);
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.fill = GridBagConstraints.NONE;
        g.anchor = GridBagConstraints.CENTER; g.weightx = 1;
        root.add(buttons, g);
        row++;

        JPanel buttons2 = new JPanel();
        buttons2.add(btn_sql);
        buttons2.add(btn_history);
        g.gridx = 0; g.gridy = row; g.gridwidth = 2;
        root.add(buttons2, g);
        row++;

        g.fill = GridBagConstraints.HORIZONTAL; g.anchor = GridBagConstraints.WEST;
        g.gridx = 0; g.gridy = row; g.gridwidth = 2; g.weightx = 1;
        root.add(lbl_status, g);

        setContentPane(root);
    }

    private void wire() {
        cbo_algorithm.addActionListener(e -> {
            String algorithm = (String) cbo_algorithm.getSelectedItem();
            txt_key.setText(CipherTongHop.sampleKey(algorithm));
            lbl_hint.setText("Khóa mẫu: " + CipherTongHop.sampleKey(algorithm));
        });
        btn_encrypt.addActionListener(e -> {
            String algorithm = (String) cbo_algorithm.getSelectedItem();
            String input = txt_plaintext.getText();
            try {
                String result = CipherTongHop.encrypt(algorithm, input, txt_key.getText());
                txt_ciphertext.setText(result);
                String saved = HistoryDao.tryInsert(algorithm, "ENCRYPT", input, result);
                lbl_status.setText("Đã mã hóa " + algorithm + ". " + saved);
            } catch (IllegalArgumentException ex) {
                JOptionPane.showMessageDialog(this, ex.getMessage(), "Dữ liệu không hợp lệ", JOptionPane.ERROR_MESSAGE);
            }
        });
        btn_decrypt.addActionListener(e -> {
            String algorithm = (String) cbo_algorithm.getSelectedItem();
            String input = txt_ciphertext.getText();
            try {
                String result = CipherTongHop.decrypt(algorithm, input, txt_key.getText());
                txt_plaintext.setText(result);
                String saved = HistoryDao.tryInsert(algorithm, "DECRYPT", input, result);
                lbl_status.setText("Đã giải mã " + algorithm + ". " + saved);
            } catch (IllegalArgumentException ex) {
                JOptionPane.showMessageDialog(this, ex.getMessage(), "Dữ liệu không hợp lệ", JOptionPane.ERROR_MESSAGE);
            }
        });
        btn_open.addActionListener(e -> {
            String path = FileTextIO.openText(this, txt_ciphertext);
            if (path != null) {
                lbl_status.setText("Đã mở tệp: " + path);
            }
        });
        btn_save.addActionListener(e -> {
            String path = FileTextIO.saveText(this, txt_ciphertext, "ciphertext.txt");
            if (path != null) {
                lbl_status.setText("Đã lưu tệp: " + path);
            }
        });
        btn_sql.addActionListener(e -> new frm_KetNoiSQL().setVisible(true));
        btn_history.addActionListener(e -> new frm_LichSu().setVisible(true));
    }
}
